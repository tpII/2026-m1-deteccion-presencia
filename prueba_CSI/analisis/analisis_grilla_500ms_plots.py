"""Gráficos de línea de tiempo y matrices sobre grilla común para analisis_grilla_500ms.py."""

from datetime import datetime
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from analisis_prueba_conjunta_plots import COLORS, GRID, INK, INK2, style


def plot_timeline(ev, samples, cal, *, out_dir, grid_s, names, title, local):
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
        bars = [(xi, grid_s / 60) for xi, v in zip(x, vals) if v]
        ax.broken_barh(bars, (y0 + 0.15, 0.7), color=COLORS[key])
    excl = [(xi, grid_s / 60) for xi, k in zip(x, keep) if not k]
    for axx in axes:
        axx.broken_barh(excl, (-10, 100), color='#ecebe7', zorder=0)
    ax.set_yticks([2.5, 1.5, 0.5], [label for _, label, _ in rows])
    ax.tick_params(axis='y', length=0, labelsize=9, labelcolor=INK)
    ax.set_ylim(0, 3.9)
    style(ax)
    ax.spines['left'].set_visible(False)
    ax.set_title(f'Estado de cada sensor en la grilla común de {grid_s * 1000:.0f} ms '
                 '(gris: instantes no evaluados)', loc='left', fontsize=10, color=INK, pad=4)
    for s in names:
        sel = ev['scene'] == s
        if sel.any():
            a, b = x[sel].min(), x[sel].max()
            for axx in axes:
                axx.axvline(a, color='#d6d5d0', lw=0.8, zorder=1)
            ax.text((a + b) / 2, 3.1, names[s], ha='center', va='bottom', fontsize=8.5, color=INK2, linespacing=1.0)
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
        style(axx)
        axx.grid(axis='y', color=GRID, lw=0.8)
        axx.set_axisbelow(True)
        axx.set_title(f'CSI: indicador de {name} (muestras originales)', loc='left', fontsize=10, color=INK)
    axes[-1].set_xlim(0, x[-1] + grid_s / 60)
    hora0 = datetime.fromtimestamp(t0, local).strftime('%H:%M:%S')
    axes[-1].set_xlabel(f'minutos desde el inicio de la evaluación ({hora0} hora local)', fontsize=9, color=INK2)
    fig.suptitle(title, x=0.08, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.86, left=0.12, right=0.98, bottom=0.08)
    fig.savefig(os.path.join(out_dir, 'linea_de_tiempo_grilla.png'), dpi=200, facecolor='white')
    plt.close(fig)


def plot_matrices(matrices, n, *, out_dir, grid_s, cases, metrics_fn):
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
        sens, spec, acc = metrics_fn(m)
        ax.set_title(f'{cases[c]}  ·  sensibilidad {sens * 100:.0f} %  ·  especificidad {spec * 100:.0f} %',
                     fontsize=10, color=INK, loc='left')
    axes[0].set_ylabel('Situación real', fontsize=9, color=INK2)
    fig.suptitle(f'Matrices de confusión sobre la grilla común de {grid_s * 1000:.0f} ms (N = {n} instantes por sensor)',
                 x=0.04, ha='left', fontsize=12.5, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.8, left=0.1, right=0.98, bottom=0.1, wspace=0.35)
    fig.savefig(os.path.join(out_dir, 'matrices_confusion_grilla.png'), dpi=200, facecolor='white')
    plt.close(fig)
