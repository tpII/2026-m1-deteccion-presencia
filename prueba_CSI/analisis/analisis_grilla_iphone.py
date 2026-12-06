"""
Prueba conjunta PIR + CSI con el iPhone como punto de acceso (28/11/2026), evaluada con la misma
grilla comun de 500 ms que la prueba con router (ver analisis_grilla_500ms.py).

Secuencia (hora local): 15:07:41 vacio | 15:08:56 caminando | ~15:10:00 sentado al costado del PIR |
15:11:19 afuera | 15:12:23 fin. Las horas de vacio, entrada y salida son las marcas de la web; el paso
de caminando a sentado se tomo a las 15:10:00 (unos 60 s despues de entrar) y, para la tabla por
situacion, se descartan +-10 s alrededor de ese cambio.

Uso: python analisis_grilla_iphone.py [ruta/a/presence-hardware.db]
Salida: resultados/prueba_iphone_grilla/
"""
import os

import numpy as np

import analisis_grilla_500ms as grilla
import analisis_prueba_conjunta as base

DAY = '2026-11-28'
base.DAY = DAY
base.RUN_START, base.RUN_END = f'{DAY}T18:07:30', f'{DAY}T18:12:30'
CHANGES = {'sentado': f'{DAY}T18:10:00'}
NAMES = {'vacio': 'Vacío', 'caminando': 'Caminando', 'sentado': 'Sentado quieto\n(costado del PIR)',
         'afuera': 'Afuera'}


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
grilla.OUT = os.path.join(base.HERE, 'resultados', 'prueba_iphone_grilla')
grilla.HEADER = 'Prueba conjunta 2026-11-28, 15:07 a 15:12 (hora local), iPhone como punto de acceso.'
grilla.TITLE = 'Con el iPhone como emisor, el CSI detecta presencia con la habitación vacía'

if __name__ == '__main__':
    grilla.main()
