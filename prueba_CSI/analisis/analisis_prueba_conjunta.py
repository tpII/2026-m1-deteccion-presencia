"""
Analisis de la prueba conjunta PIR + CSI (23/11/2026, Depto emi, router Wi-Fi).

Lee la base de datos del backend (solo lectura) y usa:
  - telemetry: muestras de ambos sensores (hora de llegada y presencia detectada; en CSI, indicadores)
  - observations: presencia observada, marcada a mano desde la web (verdad de referencia)
  - csi_calibration_events: calibracion vigente del CSI (umbrales)

Genera en resultados/prueba_conjunta/:
  linea_de_tiempo.png, matrices_confusion.png, resumen.txt

Uso: python analisis_prueba_conjunta.py [ruta/a/presence-hardware.db]
"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'backend', 'presence-hardware.db')
OUT = os.path.join(HERE, 'resultados', 'prueba_conjunta')
LOCAL = timezone(timedelta(hours=-3))
DAY = '2026-11-23'
RUN_START, RUN_END = f'{DAY}T13:41:00', f'{DAY}T13:49:00'   # 10:41 a 10:49 hora local
SETUP_S = 15        # se descartan los primeros 15 s (el operador sale de la habitacion)
MARGIN_S = 8        # se descartan +-8 s alrededor de cada cambio de marca (demora de marcar a mano)
SCENE_MARGIN_S = 10 # +-10 s alrededor de los cambios de situacion anotados al minuto
STABLE_S = 2.0      # para la latencia, el nuevo estado debe mantenerse al menos 2 s
# Cambios de situacion dentro de "presencia", anotados a mano (hora local -> UTC)
SCENE_CHANGES = {'sentado': f'{DAY}T13:44:00', 'fuera_pir': f'{DAY}T13:45:00'}
NAMES = {'vacio': 'Vacío', 'caminando': 'Caminando', 'sentado': 'Sentado quieto',
         'fuera_pir': 'Quieto fuera\ndel PIR', 'afuera': 'Afuera', 'caminando2': 'Caminando'}
CASES = {'pir': 'PIR', 'csi_router': 'CSI'}
COLORS = {'pir': '#eb6834', 'csi_router': '#2a78d6', 'real': '#52514e'}
INK, INK2, GRID = '#0b0b0b', '#52514e', '#e4e3df'


def ts(text):
    return datetime.fromisoformat(text).timestamp()


def load():
    db = sqlite3.connect(f'file:{os.path.abspath(DB)}?mode=ro', uri=True, timeout=10)
    marks = {c: [(ts(t), s) for t, s in db.execute(
        'SELECT observed_at, scenario FROM observations WHERE case_id=? AND observed_at BETWEEN ? AND ? '
        'ORDER BY observed_at', (c, RUN_START, RUN_END))] for c in CASES}
    samples = {}
    for c in CASES:
        rows = db.execute('SELECT timestamp, presence, features_json FROM telemetry WHERE case_id=? AND '
                          'timestamp BETWEEN ? AND ? ORDER BY timestamp', (c, RUN_START, RUN_END)).fetchall()
        t = np.array([ts(r[0]) for r in rows])
        p = np.array([r[1] for r in rows], dtype=bool)
        feats = [json.loads(r[2]) if r[2] else {} for r in rows]
        samples[c] = (t, p, feats)
    cal = db.execute('SELECT finished_at, movement_threshold, shape_threshold, sample_count FROM '
                     'csi_calibration_events WHERE finished_at <= ? ORDER BY finished_at DESC LIMIT 1',
                     (RUN_START,)).fetchone()
    return marks, samples, cal


def truth_and_scene(t, marks):
    """Presencia real (ultima marca anterior) y situacion de cada muestra."""
    truth = np.full(len(t), np.nan)
    scene = np.empty(len(t), dtype=object)
    mt = [m[0] for m in marks]
    presents = [m[0] for m in marks if m[1] == 'present']
    for i, ti in enumerate(t):
        k = np.searchsorted(mt, ti, side='right') - 1
        if k < 0 or marks[k][1] is None:
            continue
        truth[i] = marks[k][1] != 'absent'
        if marks[k][1] == 'absent':
            scene[i] = 'vacio' if k == 0 else 'afuera'
        elif marks[k][0] == presents[-1]:
            scene[i] = 'caminando2'
        elif ti < ts(SCENE_CHANGES['sentado']):
            scene[i] = 'caminando'
        elif ti < ts(SCENE_CHANGES['fuera_pir']):
            scene[i] = 'sentado'
        else:
            scene[i] = 'fuera_pir'
    return truth, scene


def keep_mask(t, marks, scene_margin=False):
    keep = t >= marks[0][0] + SETUP_S
    for m in marks[1:]:
        keep &= np.abs(t - m[0]) > MARGIN_S
    if scene_margin:
        for change in SCENE_CHANGES.values():
            keep &= np.abs(t - ts(change)) > SCENE_MARGIN_S
    return keep


def latency(t, p, mark_t, entering, quiet_s=5.0):
    """Segundos desde la marca hasta el cambio del sensor.

    Entrada: primera deteccion precedida por al menos `quiet_s` sin deteccion.
    Salida: ultima deteccion seguida por al menos `quiet_s` sin deteccion.
    """
    sel = (t > mark_t - 20) & (t < mark_t + 30)
    tt, pp = t[sel], p[sel]
    on = tt[pp]
    if entering:
        for x in on:
            before = on[(on < x) & (on > x - quiet_s)]
            if len(before) == 0 and x > tt[0] + quiet_s:
                return x - mark_t
        return None
    for x in on:
        if x > mark_t + 25:
            break
        after = on[(on > x) & (on < x + quiet_s)]
        if len(after) == 0 and x >= mark_t - 20:
            later = on[on > x]
            if len(later) == 0 or later[0] - x >= quiet_s:
                if x >= mark_t - 2 or not np.any(on > x):
                    return x - mark_t
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    marks, samples, cal = load()
    lines = [f'Prueba conjunta {DAY}, 10:41 a 10:49 (hora local). Base: {os.path.basename(DB)}',
             f'Calibracion CSI vigente: umbral movimiento {cal[1]:.4f}, forma {cal[2]:.4f} ({cal[3]} paquetes)',
             f'Se descartan los primeros {SETUP_S} s y +-{MARGIN_S} s alrededor de cada cambio de marca.', '']
    per_scene, matrices, quiet = {}, {}, {}
    for c, (t, p, _) in samples.items():
        truth, scene = truth_and_scene(t, marks[c])
        valid = ~np.isnan(truth)
        dur = (t[-1] - t[0])
        lines.append(f'{CASES[c]}: {len(t)} muestras en {dur:.0f} s ({len(t) / dur:.1f} por segundo)')
        k = keep_mask(t, marks[c]) & valid
        y, d = truth[k].astype(bool), p[k]
        matrices[c] = np.array([[np.sum(y & d), np.sum(y & ~d)], [np.sum(~y & d), np.sum(~y & ~d)]])
        ks = keep_mask(t, marks[c], scene_margin=True) & valid
        per_scene[c] = {s: (np.mean(p[ks & (scene == s)]) * 100, np.sum(ks & (scene == s)) / (len(t) / dur))
                        for s in NAMES}
        q = k & np.isin(scene, ['sentado', 'fuera_pir'])
        quiet[c] = np.mean(p[q]) * 100
        samples[c] = (t, p, samples[c][2], truth, scene)

    lines += ['', 'Porcentaje del tiempo con presencia detectada, por situacion (se descartan ademas +-10 s',
              'alrededor de los cambios de situacion anotados al minuto):',
              f'{"situacion":22s}{"real":>9s}{"PIR":>8s}{"CSI":>8s}{"duracion util":>16s}']
    for s in NAMES:
        real = 'ausente' if s in ('vacio', 'afuera') else 'presente'
        lines.append(f'{NAMES[s].replace(chr(10), " "):22s}{real:>9s}{per_scene["pir"][s][0]:7.0f}%'
                     f'{per_scene["csi_router"][s][0]:7.0f}%{per_scene["pir"][s][1]:13.0f} s')

    lines += ['', 'Matrices de confusion (porcentaje del tiempo evaluado):']
    for c, m in matrices.items():
        tp, fn, fp, tn = m.ravel()
        sens, spec, acc = tp / (tp + fn), tn / (tn + fp), (tp + tn) / m.sum()
        lines.append(f'{CASES[c]}: VP {tp} FN {fn} FP {fp} VN {tn} | sensibilidad {sens * 100:.0f}% | '
                     f'especificidad {spec * 100:.0f}% | exactitud {acc * 100:.0f}%')
    lines.append(f'Persona quieta (sentado + fuera del PIR): PIR detecta {quiet["pir"]:.0f}% del tiempo, '
                 f'CSI {quiet["csi_router"]:.0f}%')

    lines += ['', 'Tiempos respecto de cada marca (s). Entrada: primera deteccion tras >= 5 s sin detectar.',
              'Salida: ultima deteccion antes de >= 5 s sin detectar. Negativo = antes de la marca',
              '(la persona ya se estaba moviendo al marcar). Lo confiable es la diferencia PIR-CSI.']
    for c, (t, p, *_rest) in samples.items():
        out = []
        for mt, sc in marks[c][1:]:
            if sc is None:
                continue
            target = sc != 'absent'
            lat = latency(t, p, mt, entering=target)
            hora = datetime.fromtimestamp(mt, LOCAL).strftime('%H:%M:%S')
            when = '' if lat is None else datetime.fromtimestamp(mt + lat, LOCAL).strftime('%H:%M:%S.%f')[:10]
            out.append(f'{"entrada" if target else "salida"} (marca {hora}): '
                       f'{"sin cambio" if lat is None else f"cambio {when} ({lat:+.1f} s)"}')
        lines.append(f'{CASES[c]}: ' + ' | '.join(out))

    report = '\n'.join(lines)
    print(report)
    with open(os.path.join(OUT, 'resumen.txt'), 'w', encoding='utf-8') as fh:
        fh.write(report + '\n')
    plot_timeline(samples, marks, cal)
    plot_matrices(matrices)


def style(ax):
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)


def to_min(t, t0):
    return (t - t0) / 60


def plot_timeline(samples, marks, cal):
    t0 = marks['csi_router'][0][0]
    fig, axes = plt.subplots(3, 1, figsize=(11, 6.4), sharex=True,
                             gridspec_kw={'height_ratios': [1.25, 1, 1.6], 'hspace': 0.35})
    ax = axes[0]
    rows = [('real', 'Presencia real'), ('pir', 'PIR'), ('csi_router', 'CSI')]
    for r, (key, label) in enumerate(rows):
        src = 'csi_router' if key == 'real' else key
        t, p, _, truth, scene = samples[src]
        vals = np.nan_to_num(truth).astype(bool) if key == 'real' else p
        x = to_min(t, t0)
        vals = vals & (x >= 0)
        y0 = len(rows) - 1 - r
        starts = np.flatnonzero(np.diff(np.r_[0, vals.astype(int), 0]) == 1)
        ends = np.flatnonzero(np.diff(np.r_[0, vals.astype(int), 0]) == -1) - 1
        bars = [(x[s], max(x[e] - x[s], 0.003)) for s, e in zip(starts, ends)]
        ax.broken_barh(bars, (y0 + 0.15, 0.7), color=COLORS[key])
    ax.set_yticks([2.5, 1.5, 0.5], [label for _, label in rows])
    ax.tick_params(axis='y', length=0, labelsize=9, labelcolor=INK)
    ax.set_ylim(0, 3.9)
    style(ax); ax.spines['left'].set_visible(False)
    ax.set_title('Detección de presencia (barra = presencia detectada)', loc='left', fontsize=10, color=INK, pad=4)
    t, _, _, _, scene = samples['csi_router']
    x = to_min(t, t0)
    for s in NAMES:
        sel = scene == s
        if sel.any():
            a, b = x[sel].min(), x[sel].max()
            for axx in axes:
                axx.axvline(a, color=GRID, lw=0.8, zorder=0)
            ax.text((a + b) / 2, 3.1, NAMES[s], ha='center', va='bottom', fontsize=8.5, color=INK2, linespacing=1.0)

    for axx, (key, name, thr) in zip(axes[1:], [('movement_index', 'movimiento', cal[1]),
                                                ('shape_index', 'forma', cal[2])]):
        t, _, feats, _, _ = samples['csi_router']
        v = np.array([f.get(key) if f.get(key) is not None else np.nan for f in feats], dtype=float)
        x = to_min(t, t0)
        v[x < 0] = np.nan
        axx.plot(x, v, color=COLORS['csi_router'], lw=1.3)
        axx.axhline(thr, color=INK2, lw=1, ls=(0, (4, 3)))
        axx.text(to_min(t, t0)[-1], thr, f' umbral {thr:.3f}'.replace('.', ','), va='bottom', ha='right',
                 fontsize=8.5, color=INK2)
        axx.set_ylim(0, None)
        style(axx); axx.grid(axis='y', color=GRID, lw=0.8); axx.set_axisbelow(True)
        axx.set_title(f'CSI: indicador de {name}', loc='left', fontsize=10, color=INK)
    axes[-1].set_xlim(0, to_min(samples['csi_router'][0], t0)[-1])
    axes[-1].set_xlabel('minutos desde la primera marca (10:41:35 hora local)', fontsize=9, color=INK2)
    fig.suptitle('El CSI sigue detectando a la persona quieta; el PIR la pierde', x=0.08, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.86, left=0.12, right=0.98, bottom=0.08)
    fig.savefig(os.path.join(OUT, 'linea_de_tiempo.png'), dpi=200, facecolor='white')
    plt.close(fig)


def plot_matrices(matrices):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.9))
    for ax, (c, m) in zip(axes, matrices.items()):
        pct = m / m.sum() * 100
        ax.imshow(np.array([[1, 0], [0, 1]]), cmap=matplotlib.colors.ListedColormap(['#f3e3e1', '#e6efe8']))
        for i in range(2):
            for j in range(2):
                tag = [['Verdadero\npositivo', 'Falso\nnegativo'], ['Falso\npositivo', 'Verdadero\nnegativo']][i][j]
                ax.text(j, i, f'{pct[i, j]:.1f} %'.replace('.', ','), ha='center', va='center', fontsize=14,
                        fontweight='bold', color=INK)
                ax.text(j, i + 0.3, tag.replace('\n', ' '), ha='center', va='center', fontsize=8.5, color=INK2)
        ax.set_xticks([0, 1], ['Detectó presencia', 'No detectó'])
        ax.set_yticks([0, 1], ['Presente', 'Ausente'])
        ax.tick_params(length=0, labelsize=9, colors=INK2)
        for s in ax.spines.values():
            s.set_visible(False)
        tp, fn, fp, tn = m.ravel()
        ax.set_title(f'{CASES[c]}  ·  sensibilidad {tp / (tp + fn) * 100:.0f} %  ·  especificidad '
                     f'{tn / (tn + fp) * 100:.0f} %', fontsize=10, color=INK, loc='left')
    axes[0].set_ylabel('Situación real', fontsize=9, color=INK2)
    fig.suptitle('Matrices de confusión (porcentaje del tiempo evaluado)', x=0.04, ha='left', fontsize=13,
                 fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.8, left=0.1, right=0.98, bottom=0.1, wspace=0.35)
    fig.savefig(os.path.join(OUT, 'matrices_confusion.png'), dpi=200, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    main()
