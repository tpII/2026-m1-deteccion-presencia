"""Gráficos de línea de tiempo y matrices de confusión para analisis_prueba_conjunta.py."""

import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

COLORS = {'pir': '#eb6834', 'csi_router': '#2a78d6', 'real': '#52514e'}
INK, INK2, GRID = '#0b0b0b', '#52514e', '#e4e3df'


def style(ax):
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)


def to_min(t, t0):
    return (t - t0) / 60


def plot_timeline(samples, marks, cal, out_dir, names):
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
    style(ax)
    ax.spines['left'].set_visible(False)
    ax.set_title('Detección de presencia (barra = presencia detectada)', loc='left', fontsize=10, color=INK, pad=4)
    t, _, _, _, scene = samples['csi_router']
    x = to_min(t, t0)
    for s in names:
        sel = scene == s
        if sel.any():
            a, b = x[sel].min(), x[sel].max()
            for axx in axes:
                axx.axvline(a, color=GRID, lw=0.8, zorder=0)
            ax.text((a + b) / 2, 3.1, names[s], ha='center', va='bottom', fontsize=8.5, color=INK2, linespacing=1.0)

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
        style(axx)
        axx.grid(axis='y', color=GRID, lw=0.8)
        axx.set_axisbelow(True)
        axx.set_title(f'CSI: indicador de {name}', loc='left', fontsize=10, color=INK)
    axes[-1].set_xlim(0, to_min(samples['csi_router'][0], t0)[-1])
    axes[-1].set_xlabel('minutos desde la primera marca (10:41:35 hora local)', fontsize=9, color=INK2)
    fig.suptitle('El CSI sigue detectando a la persona quieta; el PIR la pierde', x=0.08, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.86, left=0.12, right=0.98, bottom=0.08)
    fig.savefig(os.path.join(out_dir, 'linea_de_tiempo.png'), dpi=200, facecolor='white')
    plt.close(fig)


def plot_matrices(matrices, out_dir, cases):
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
        ax.set_title(f'{cases[c]}  ·  sensibilidad {tp / (tp + fn) * 100:.0f} %  ·  especificidad '
                     f'{tn / (tn + fp) * 100:.0f} %', fontsize=10, color=INK, loc='left')
    axes[0].set_ylabel('Situación real', fontsize=9, color=INK2)
    fig.suptitle('Matrices de confusión (porcentaje del tiempo evaluado)', x=0.04, ha='left', fontsize=13,
                 fontweight='bold', color=INK)
    fig.subplots_adjust(top=0.8, left=0.1, right=0.98, bottom=0.1, wspace=0.35)
    fig.savefig(os.path.join(out_dir, 'matrices_confusion.png'), dpi=200, facecolor='white')
    plt.close(fig)
