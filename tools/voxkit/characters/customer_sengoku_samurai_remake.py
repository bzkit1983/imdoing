"""Character config: customer_sengoku_samurai_remake (安土桃山武士 Samurai).

Sheet: docs/concepts/elite-apose/11_sengoku_samurai_apose.jpg (1152x864 narrow A-pose).
Built with voxkit.sheetnpc.
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'customer_sengoku_samurai_remake', ''
SHEET = sheet_path('11_sengoku_samurai_apose.jpg')
S = 449.0 / 117.0
GRID = (66, 54, 117)
CXV = 33.0
FRONT = dict(cx=211.0, ground=483.0)
BACK = dict(cx=591.0, ground=483.0)
SIDE = dict(front=858.0, yoff=3.0, ground=483.0)
TITLE_ZH = '安土桃山武士 Samurai'
BACK['cx'] = 577.5
HEAD_Z = 78
TORSO_Z = (20, 78)
LEG_Z = 20
YF = 11
FACE_X = (20, 46)
FACE_ZR = (78, 98)
CHEEK_BACK = 25
SKIN_REF = (230, 185, 153)
HAIR_REFS = [(44, 44, 44), (42, 42, 40), (30, 30, 30), (60, 60, 60)]
HAIR_Z0 = 84
ARMS = dict(z=(36, 74), r=5.5)
SIDE_SKIN = [(10, 24, 78, 93)]
# daisho (katana + wakizashi) at the LEFT hip, sheathed: erased from the sheet, rebuilt by hand.
# The old SIDE stroke ((856,266,1064,398), 44) was a 44px-wide line that also
# wiped the hanging left hand (and its skin colour) sitting in front of the
# swords. Split each saya around the hand so the arm stays in the SIDE hull.
ERASE = [((229, 258, 324, 388), 24),
         # katana: kashira -> just before the hand, then just after the hand -> kojiri
         ((868, 275, 922, 312), 16),
         ((976, 350, 1066, 406), 16),
         # wakizashi
         ((860, 265, 924, 305), 14),
         ((976, 338, 1050, 380), 14),
         ((459, 322, 522, 398), 24)]
SWORDS = [dict(p0=(38.0, 2.5, 57.0), p1=(61.0, 52.0, 25.0), r=1.4),
          dict(p0=(40.0, 6.0, 53.0), p1=(57.0, 41.0, 31.0), r=1.2)]
TSUKA = (44, 40, 38); GOLD = (196, 160, 92); SAYA = (34, 32, 32)

HEAD_SIDE = dict(nmin=0.3, hair=True, skin=[(11, 16, 89, 93)])  # side surface = sheet SIDE (eye box stays skin)
FACE_FILL_Y = 25                  # flat cheek wall back to the ear (SIDE ear at y 25-29)
CHIN_LEDGE = True
FEAT_NOT = [(17, 19, 83, 98), (46, 49, 83, 98)]   # hair at the face edge is not a feature
ROUND_P = (2.8, 2.5, 2.6)        # rounder torso / hakama; head stays 2.6

HAIR_TOP_Z = 100
K = 18
FEET = dict(z1=5, src=7, grow=0, toe=1)


_BODY = [None]


def shape_hook(K_, occ, smp):
    _BODY[0] = occ.copy()
    for s in SWORDS:
        occ |= K_.segment(occ.shape, s['p0'], s['p1'], s['r'])[0]
    # hanging left hand sits in front of the saya (sheet SIDE). drop any
    # sword voxels that would hide it; the tsuka (z ~ 53-57) is above this box.
    body = _BODY[0]
    x0, x1, y0, y1, z0, z1 = 44, 63, 0, 27, 32, 48
    occ[x0:x1, y0:y1, z0:z1] = body[x0:x1, y0:y1, z0:z1]
    return occ


def props(K_, occ, col, smp):
    import numpy as np
    body = _BODY[0]
    for s in SWORDS:
        m, t = K_.segment(occ.shape, s['p0'], s['p1'], s['r'])
        m = m & ~body                       # don't overpaint the hanging hand
        L = np.linalg.norm(np.subtract(s['p1'], s['p0']))
        col[m] = SAYA
        grip = m & (t < 0.24)
        col[grip] = TSUKA
        X, Y, Z = np.nonzero(grip)
        dia = ((np.round(t[X, Y, Z] * L).astype(int) % 3) == 0)
        col[X[dia], Y[dia], Z[dia]] = GOLD                        # gold diamonds on the black grip wrap
        col[m & (t < 1.2 / L)] = GOLD                             # kashira
        col[m & (t > 0.24) & (t < 0.24 + 1.5 / L)] = GOLD         # tsuba
        col[m & (t > 1 - 1.5 / L)] = GOLD                         # kojiri

if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
