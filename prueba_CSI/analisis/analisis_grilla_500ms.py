"""
Prueba conjunta PIR + CSI evaluada sobre una grilla temporal comun (23/11/2026, router Wi-Fi).

Ambos sensores se adquieren a su propio ritmo (PIR cada 100 ms, CSI ~20 paquetes/s) y el backend
guarda cada muestra en SQLite con su hora de llegada. Para compararlos con el mismo N se aplica, en
este postprocesamiento, un "tic" comun cada GRID_S segundos: en cada instante de la grilla se toma
el ultimo dato de cada sensor anterior a ese instante (lo mismo que haria un tic en vivo).

Tablas usadas: telemetry (muestras), observations (presencia observada), csi_calibration_events.

Las latencias de entrada y salida se calculan con las horas originales (sin grilla).

Uso: python analisis_grilla_500ms.py [ruta/a/presence-hardware.db]
Salida: resultados/prueba_conjunta_grilla/
"""
import os
from datetime import datetime

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import analisis_prueba_conjunta as base
from analisis_prueba_conjunta import (CASES, COLORS, GRID, INK, INK2, LOCAL, MARGIN_S, NAMES,
                                      SCENE_CHANGES, SCENE_MARGIN_S, SETUP_S, latency, style, ts)

GRID_S = 0.5          # periodo de la grilla comun
MAX_AGE_S = 1.0       # si el ultimo dato de un sensor es mas viejo, ese instante queda "sin dato"
ROBUSTNESS = (0.25, 0.5, 1.0)
OUT = os.path.join(base.HERE, 'resultados', 'prueba_conjunta_grilla')
HEADER = 'Prueba conjunta 2026-11-23, 10:41 a 10:49 (hora local), router Wi-Fi.'
TITLE = 'El CSI sigue detectando a la persona quieta; el PIR la pierde'
EVAL_END = None  # hora UTC ISO para cortar la evaluacion antes de 'Terminar observacion'


def exit_time(t, p, mark_t, quiet_s=5.0, lead_s=5.0, after_s=30.0):
    """Salida: primer instante desde (marca - lead_s) en que el sensor pasa a ausencia y se mantiene
    al menos quiet_s. Ademas cuenta las re-detecciones breves en los after_s siguientes."""
    sel = t >= mark_t - lead_s
    tt, pp = t[sel], p[sel]
    on = tt[pp]
    for i, (ti, pi) in enumerate(zip(tt, pp)):
        if pi:
            continue
        nxt = on[on > ti]
        if len(nxt) == 0 or nxt[0] - ti >= quiet_s:
            later = on[(on > ti) & (on <= ti + after_s)]
            bursts = int(np.sum(np.diff(np.r_[-np.inf, later]) > 1.0)) if len(later) else 0
            return ti - mark_t, bursts
    return None, 0


def state_on_grid(t, p, grid):
    """Ultimo dato de cada sensor anterior a cada instante de la grilla."""
    idx = np.searchsorted(t, grid, side='right') - 1
    ok = idx >= 0
    idx = np.clip(idx, 0, None)
    age = grid - t[idx]
    return p[idx], ok & (age <= MAX_AGE_S)


def evaluate(samples, marks, grid_s):
    start = max(m[0][0] for m in marks.values()) + SETUP_S
    end = min(m[-1][0] for m in marks.values())          # "Terminar observacion"
    if EVAL_END:                                           # recorte opcional (tramo sin marcar)
        end = min(end, ts(EVAL_END))
    grid = np.arange(start, end, grid_s)
    # Presencia real y situacion: con las marcas del CSI (fuera de las transiciones coinciden con las del PIR)
    truth, scene = base.truth_and_scene(grid, marks['csi_router'])
    truth_pir, _ = base.truth_and_scene(grid, marks['pir'])
    keep = ~np.isnan(truth)
    all_marks = [m[0] for c in marks for m in marks[c][1:]]
    for mt in all_marks:                                   # transiciones de ambos sensores
        keep &= np.abs(grid - mt) > MARGIN_S
    state, valid = {}, {}
    for c, (t, p, *_r) in samples.items():
        state[c], valid[c] = state_on_grid(t, p, grid)
        keep &= valid[c]                                   # mismos instantes para ambos
    disagree = int(np.sum(keep & (truth != truth_pir)))
    keep_scene = keep.copy()
    for change in SCENE_CHANGES.values():
        keep_scene &= np.abs(grid - ts(change)) > SCENE_MARGIN_S
    return dict(grid=grid, truth=truth, scene=scene, keep=keep, keep_scene=keep_scene,
                state=state, valid=valid, disagree=disagree)


def confusion(ev, c):
    k = ev['keep']
    y, d = ev['truth'][k].astype(bool), ev['state'][c][k]
    return np.array([[np.sum(y & d), np.sum(y & ~d)], [np.sum(~y & d), np.sum(~y & ~d)]])


def metrics(m):
    tp, fn, fp, tn = m.ravel()
    return tp / (tp + fn), tn / (tn + fp), (tp + tn) / m.sum()


def main():
    os.makedirs(OUT, exist_ok=True)
    marks, samples, cal = base.load()
    ev = evaluate(samples, marks, GRID_S)
    n_total, n_eval = len(ev['grid']), int(ev['keep'].sum())
    lines = [HEADER,
             f'Calibracion CSI: umbral movimiento {cal[1]:.4f}, forma {cal[2]:.4f} ({cal[3]} paquetes).',
             '', 'Muestras originales en la base de datos (tabla telemetry):']
    for c, (t, *_r) in samples.items():
        dur = t[-1] - t[0]
        lines.append(f'  {CASES[c]}: {len(t)} muestras en {dur:.0f} s ({len(t) / dur:.1f} por segundo)')
    lines += ['', f'Grilla comun cada {GRID_S * 1000:.0f} ms: {n_total} instantes; se evaluan {n_eval} para AMBOS',
              f'sensores (se descartan los primeros {SETUP_S} s, +-{MARGIN_S} s alrededor de las marcas de ambos',
              f'sensores y los instantes en que algun sensor no tenia dato de menos de {MAX_AGE_S:.0f} s).',
              f'Instantes evaluados donde las marcas de PIR y CSI no coinciden: {ev["disagree"]}', '',
              'Presencia detectada por situacion (instantes de la grilla; ademas se descartan +-10 s alrededor',
              'de los cambios de situacion anotados al minuto):',
              f'  {"situacion":22s}{"real":>9s}{"PIR":>16s}{"CSI":>16s}']
    per_scene = {}
    for s in NAMES:
        sel = ev['keep_scene'] & (ev['scene'] == s)
        n = int(sel.sum())
        row = {c: int(ev['state'][c][sel].sum()) for c in CASES}
        per_scene[s] = (n, row)
        real = 'ausente' if s in ('vacio', 'afuera') else 'presente'
        cells = ''.join(f'{row[c]:>5d}/{n:<4d}({row[c] / n * 100:3.0f}%)' for c in CASES)
        lines.append(f'  {NAMES[s].replace(chr(10), " "):22s}{real:>9s}   {cells}')

    lines += ['', f'Matrices de confusion (N = {n_eval} instantes para cada sensor):']
    matrices = {}
    for c in CASES:
        m = matrices[c] = confusion(ev, c)
        sens, spec, acc = metrics(m)
        tp, fn, fp, tn = m.ravel()
        lines.append(f'  {CASES[c]}: VP {tp}  FN {fn}  FP {fp}  VN {tn} | sensibilidad {sens * 100:.1f}% | '
                     f'especificidad {spec * 100:.1f}% | exactitud {acc * 100:.1f}%')
    quiet = ev['keep'] & np.isin(ev['scene'], ['sentado', 'fuera_pir'])
    lines.append('  Persona quieta (sentado + fuera del PIR): ' + ', '.join(
        f'{CASES[c]} {ev["state"][c][quiet].mean() * 100:.0f}%' for c in CASES) + f' (N = {int(quiet.sum())})')

    lines += ['', 'Robustez: mismas metricas con otros periodos de grilla (sensibilidad / especificidad / exactitud):']
    for g in ROBUSTNESS:
        e = evaluate(samples, marks, g)
        parts = []
        for c in CASES:
            s_, sp, a = metrics(confusion(e, c))
            parts.append(f'{CASES[c]} {s_ * 100:.1f} / {sp * 100:.1f} / {a * 100:.1f}')
        lines.append(f'  grilla {g * 1000:4.0f} ms (N = {int(e["keep"].sum())}): ' + ' | '.join(parts))

    lines += ['', 'Latencias con las horas originales de la base de datos (sin grilla).',
              'Entrada: primera deteccion tras >= 5 s sin detectar. Salida: primer paso a ausencia que se mantiene',
              '>= 5 s (y cantidad de re-detecciones breves en los 30 s siguientes). Se mide desde la marca de cada',
              'sensor; negativo = antes de la marca. Como las marcas son manuales, lo mas confiable es la',
              'diferencia entre sensores (CSI - PIR) para el mismo evento.']
    events = {}
    for c, (t, p, *_r) in samples.items():
        events[c] = []
        for mt, sc in marks[c][1:]:
            if sc is None:
                continue
            if sc != 'absent':
                events[c].append((True, mt, latency(t, p, mt, entering=True), 0))
            else:
                lat, bursts = exit_time(t, p, mt)
                events[c].append((False, mt, lat, bursts))
    for i, ((ent, mt_p, lat_p, b_p), (_e, mt_c, lat_c, b_c)) in enumerate(zip(events['pir'], events['csi_router'])):
        tipo = 'Entrada' if ent else 'Salida '
        hp = datetime.fromtimestamp(mt_p + lat_p, LOCAL).strftime('%H:%M:%S.%f')[:10]
        hc = datetime.fromtimestamp(mt_c + lat_c, LOCAL).strftime('%H:%M:%S.%f')[:10]
        diff = (mt_c + lat_c) - (mt_p + lat_p)
        extra = '' if ent else f' | re-detecciones en 30 s: PIR {b_p}, CSI {b_c}'
        lines.append(f'  {tipo} {i + 1}: PIR {hp} ({lat_p:+.1f} s) | CSI {hc} ({lat_c:+.1f} s) | '
                     f'CSI - PIR = {diff:+.1f} s{extra}')

    report = '\n'.join(lines)
    print(report)
    with open(os.path.join(OUT, 'resumen.txt'), 'w', encoding='utf-8') as fh:
        fh.write(report + '\n')
    plot_timeline(ev, samples, cal)
    plot_matrices(matrices, n_eval)


def plot_timeline(ev, samples, cal):
    grid, keep = ev['grid'], ev['keep']
    t0 = grid[0]
    x = (grid - t0) / 60
    fig, axes = plt.subplots(3, 1, figsize=(11, 6.6), sharex=True,
                             gridspec_kw={'height_ratios': [1.35, 1, 1.6], 'hspace': 0.35})
    ax = axes[0]
    rows = [('real', 'Presencia real', np.nan_to_num(ev['truth']).astype(bool)),
            ('pir', 'PIR', ev['state']['pir']), ('csi_router', 'CSI', ev['state']['csi_router'])]
    for r, (key, label, vals) in enumerate(rows):
        y0 = len(rows) - 1 - r
        bars = [(xi, GRID_S / 60) for xi, v in zip(x, vals) if v]
        ax.broken_barh(bars, (y0 + 0.15, 0.7), color=COLORS[key])
    excl = [(xi, GRID_S / 60) for xi, k in zip(x, keep) if not k]
    for axx in axes:
        axx.broken_barh(excl, (-10, 100), color='#ecebe7', zorder=0)
    ax.set_yticks([2.5, 1.5, 0.5], [label for _, label, _ in rows])
    ax.tick_params(axis='y', length=0, labelsize=9, labelcolor=INK)
    ax.set_ylim(0, 3.9)
    style(ax); ax.spines['left'].set_visible(False)
    ax.set_title(f'Estado de cada sensor en la grilla común de {GRID_S * 1000:.0f} ms '
                 '(gris: instantes no evaluados)', loc='left', fontsize=10, color=INK, pad=4)
    for s in NAMES:
        sel = ev['scene'] == s
        if sel.any():
            a, b = x[sel].min(), x[sel].max()
            for axx in axes:
                axx.axvline(a, color='#d6d5d0', lw=0.8, zorder=1)
            ax.text((a + b) / 2, 3.1, NAMES[s], ha='center', va='bottom', fontsize=8.5, color=INK2, linespacing=1.0)
    t, _p, feats, *_r = samples['csi_router']
    xs = (t - t0) / 60
    for axx, (key, name, thr) in zip(axes[1:], [('movement_index', 'movimiento', cal[1]),
                                                ('shape_index', 'forma', cal[2])]):
        v = np.array([f.get(key) if f.get(key) is not None else np.nan for f in feats], dtype=float)
        v[(xs < 0) | (xs > x[-1])] = np.nan
        axx.plot(xs, v, color=COLORS['csi_router'], lw=1.3, zorder=3)
        axx.axhline(thr, color=INK2, lw=1, ls=(0, (4, 3)), zorder=3)
        axx.text(x[-1], thr, f' umbral {thr:.3f}'.replace('.', ','), va='bottom', ha='right', fontsize=8.5,
                 color=INK2)
        axx.set_ylim(0, max(np.nanmax(v), thr) * 1.15)
        style(axx); axx.grid(axis='y', color=GRID, lw=0.8); axx.set_axisbelow(True)
        axx.set_title(f'CSI: indicador de {name} (muestras originales)', loc='left', fontsize=10, color=INK)
    axes[-1].set_xlim(0, x[-1] + GRID_S / 60)
    hora0 = datetime.fromtimestamp(t0, LOCAL).strftime('%H:%M:%S')
    axes[-1].set_xlabel(f'minutos desde el inicio de la evaluación ({hora0} hora local)', fontsize=9, color=INK2)
    fig.suptitle(TITLE, x=0.08, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.86, left=0.12, right=0.98, bottom=0.08)
    fig.savefig(os.path.join(OUT, 'linea_de_tiempo_grilla.png'), dpi=200, facecolor='white')
    plt.close(fig)


def plot_matrices(matrices, n):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.1))
    tags = [['Verdadero positivo', 'Falso negativo'], ['Falso positivo', 'Verdadero negativo']]
    for ax, (c, m) in zip(axes, matrices.items()):
        pct = m / m.sum() * 100
        ax.imshow(np.array([[1, 0], [0, 1]]), cmap=matplotlib.colors.ListedColormap(['#f3e3e1', '#e6efe8']))
        for i in range(2):
            for j in range(2):
                ax.text(j, i - 0.08, f'{m[i, j]}', ha='center', va='center', fontsize=15, fontweight='bold',
                        color=INK)
                ax.text(j, i + 0.14, f'{pct[i, j]:.1f} %'.replace('.', ','), ha='center', va='center',
                        fontsize=10, color=INK)
                ax.text(j, i + 0.33, tags[i][j], ha='center', va='center', fontsize=8.5, color=INK2)
        ax.set_xticks([0, 1], ['Detectó presencia', 'No detectó'])
        ax.set_yticks([0, 1], ['Presente', 'Ausente'])
        ax.tick_params(length=0, labelsize=9, colors=INK2)
        for s in ax.spines.values():
            s.set_visible(False)
        sens, spec, acc = metrics(m)
        ax.set_title(f'{CASES[c]}  ·  sensibilidad {sens * 100:.0f} %  ·  especificidad {spec * 100:.0f} %',
                     fontsize=10, color=INK, loc='left')
    axes[0].set_ylabel('Situación real', fontsize=9, color=INK2)
    fig.suptitle(f'Matrices de confusión sobre la grilla común de {GRID_S * 1000:.0f} ms (N = {n} instantes por sensor)',
                 x=0.04, ha='left', fontsize=12.5, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.8, left=0.1, right=0.98, bottom=0.1, wspace=0.35)
    fig.savefig(os.path.join(OUT, 'matrices_confusion_grilla.png'), dpi=200, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    main()
