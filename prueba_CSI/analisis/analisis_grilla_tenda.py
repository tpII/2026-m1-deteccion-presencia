"""
Prueba conjunta PIR + CSI con el router de la catedra (Tenda N301) como punto de acceso (30/11/2026),
evaluada con la misma grilla comun de 500 ms (ver analisis_grilla_500ms.py), y analisis de la
latencia de comunicacion (ESP32 -> broker -> backend), medida con los relojes sincronizados por NTP.

Secuencia (hora local): 17:26:12 vacio | 17:27:21 caminando | ~17:28:00 sentado fuera de la vista
del PIR | 17:29:22 afuera. La caminata de las 17:30 no se marco en la web, por lo que la evaluacion
se corta a las 17:30:00 (despues no hay presencia real registrada).

Uso: python analisis_grilla_tenda.py [ruta/a/presence-hardware.db]
Salida: resultados/prueba_tenda_grilla/
"""
import os
import sqlite3

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import analisis_grilla_500ms as grilla
import analisis_prueba_conjunta as base

DAY = '2026-11-30'
base.DAY = DAY
base.RUN_START, base.RUN_END = f'{DAY}T20:26:00', f'{DAY}T20:31:20'
CHANGES = {'sentado': f'{DAY}T20:28:00'}
NAMES = {'vacio': 'Vacío', 'caminando': 'Caminando', 'sentado': 'Sentado fuera\nde la vista del PIR',
         'afuera': 'Afuera'}
LAT_START, LAT_END = f'{DAY}T20:26:12', f'{DAY}T20:31:15'   # toda la prueba, para la latencia


def truth_and_scene(t, marks):
    truth = np.full(len(t), np.nan)
    scene = np.empty(len(t), dtype=object)
    mt = [m[0] for m in marks]
    for i, ti in enumerate(t):
        k = np.searchsorted(mt, ti, side='right') - 1
        if k < 0 or marks[k][1] is None:
            continue
        truth[i] = marks[k][1] != 'absent'
        if marks[k][1] == 'absent':
            scene[i] = 'vacio' if k == 0 else 'afuera'
        else:
            scene[i] = 'caminando' if ti < base.ts(CHANGES['sentado']) else 'sentado'
    return truth, scene


base.truth_and_scene = truth_and_scene
base.NAMES = grilla.NAMES = NAMES
base.SCENE_CHANGES = grilla.SCENE_CHANGES = CHANGES
grilla.EVAL_END = f'{DAY}T20:30:00'
grilla.OUT = os.path.join(base.HERE, 'resultados', 'prueba_tenda_grilla')
grilla.HEADER = ('Prueba conjunta 2026-11-30, 17:26 a 17:30 (hora local), router de la catedra (Tenda N301) '
                 'como punto de acceso.')
grilla.TITLE = 'Con el router de la cátedra, el CSI detecta a la persona fuera de la vista del PIR'


def latency_analysis():
    db = sqlite3.connect(f'file:{os.path.abspath(base.DB)}?mode=ro', uri=True, timeout=30)
    lat = {}
    for c in base.CASES:
        rows = db.execute('SELECT timestamp, latency_ms FROM telemetry WHERE case_id=? AND timestamp BETWEEN ? AND ? '
                          'AND latency_ms <> 0 ORDER BY timestamp', (c, LAT_START, LAT_END)).fetchall()
        lat[c] = (np.array([base.ts(r[0]) for r in rows]), np.array([r[1] for r in rows]))
    lines = ['', 'Latencia de comunicacion (hora de llegada al backend - hora de envio en el ESP32, relojes por NTP),',
             f'durante toda la prueba ({LAT_START[11:19]} a {LAT_END[11:19]} UTC):',
             f'  {"sensor":7s}{"N":>7s}{"mediana":>9s}{"media":>8s}{"p90":>8s}{"p99":>8s}{"min":>7s}{"max":>8s}'
             f'{">200 ms":>9s}{">1 s":>7s}']
    for c, (t, v) in lat.items():
        q = np.percentile(v, [50, 90, 99])
        lines.append(f'  {base.CASES[c]:7s}{len(v):7d}{q[0]:8.1f}{v.mean():8.1f}{q[1]:8.1f}{q[2]:8.1f}{v.min():7.1f}'
                     f'{v.max():8.1f}{np.mean(v > 200) * 100:8.1f}%{np.mean(v > 1000) * 100:6.1f}%')
    plot_latency(lat)
    return lines


def plot_latency(lat):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={'width_ratios': [1, 1.5], 'wspace': 0.25})
    ax = axes[0]
    for c, (_t, v) in lat.items():
        xs = np.sort(v)
        ax.plot(xs, np.arange(1, len(xs) + 1) / len(xs) * 100, color=base.COLORS[c], lw=2,
                label=f'{base.CASES[c]} (mediana {np.median(v):.0f} ms)')
    ax.set_xscale('log'); ax.set_ylim(0, 100)
    ax.set_xlabel('latencia (ms, escala logarítmica)', fontsize=9, color=base.INK2)
    ax.set_ylabel('% de mensajes con latencia menor', fontsize=9, color=base.INK2)
    ax.set_title('Distribución acumulada', loc='left', fontsize=10, color=base.INK)
    ax.legend(frameon=False, fontsize=9, labelcolor=base.INK2, loc='lower right')
    ax = axes[1]
    t0 = min(t[0] for t, _v in lat.values())
    for c, (t, v) in lat.items():
        ax.scatter((t - t0) / 60, v, s=3, color=base.COLORS[c], alpha=0.5, lw=0, label=base.CASES[c])
    ax.set_yscale('log')
    ax.set_xlabel('minutos desde el inicio de la prueba (17:26:12 hora local)', fontsize=9, color=base.INK2)
    ax.set_ylabel('latencia (ms, escala logarítmica)', fontsize=9, color=base.INK2)
    ax.set_title('Latencia de cada mensaje en el tiempo', loc='left', fontsize=10, color=base.INK)
    ax.legend(frameon=False, fontsize=9, labelcolor=base.INK2, markerscale=4)
    for a in axes:
        base.style(a); a.grid(color=base.GRID, lw=0.8); a.set_axisbelow(True)
    fig.suptitle('Latencia de comunicación ESP32 → backend', x=0.06, ha='left', fontsize=13, fontweight='bold',
                 color=base.INK)
    fig.subplots_adjust(top=0.84, left=0.07, right=0.98, bottom=0.14)
    fig.savefig(os.path.join(grilla.OUT, 'latencia_comunicacion.png'), dpi=200, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    grilla.main()
    extra = '\n'.join(latency_analysis())
    print(extra)
    with open(os.path.join(grilla.OUT, 'resumen.txt'), 'a', encoding='utf-8') as fh:
        fh.write(extra + '\n')
