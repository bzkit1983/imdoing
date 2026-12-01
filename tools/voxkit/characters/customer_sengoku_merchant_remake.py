"""Character config: customer_sengoku_merchant_remake (安土桃山商人 Merchant).

Sheet: docs/concepts/elite-apose/13_sengoku_merchant_apose.jpg (1152x864 narrow A-pose).
Built with voxkit.sheetnpc.
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'customer_sengoku_merchant_remake', ''
SHEET = sheet_path('13_sengoku_merchant_apose.jpg')
S = 438.0 / 114.0
GRID = (66, 51, 114)
CXV = 33.0
FRONT = dict(cx=219.5, ground=485.0)
BACK = dict(cx=587.0, ground=485.0)
SIDE = dict(front=871.0, yoff=3.0, ground=485.0)
TITLE_ZH = '安土桃山商人 Merchant'
BACK['cx'] = 587.5
HEAD_Z = 75
TORSO_Z = (22, 75)
LEG_Z = 22
YF = 4
FACE_X = (19, 47)
FACE_ZR = (75, 96)
CHEEK_BACK = 18
SKIN_REF = (240, 193, 158)
HAIR_REFS = [(43, 41, 42), (44, 41, 41), (30, 30, 30), (60, 58, 58)]
HAIR_Z0 = 81
ARMS = dict(z=(36, 71), r=4.5)
SIDE_SKIN = [(3, 17, 75, 92)]
# furoshiki knot "ears" beside the head in FRONT belong to the bundle on the back (SIDE: y >= 23)
HULL_YMIN = [(0, 18, 70, 86, 23), (48, 66, 70, 86, 23)]
HEAD_SIDE = dict(nmin=0.3, hair=True, skin=[(5, 12, 88, 93)])  # side surface = sheet SIDE (eye box stays skin)
FACE_FILL_Y = 16                  # flat cheek wall just in front of the ear (SIDE ear at y 17-20)
CHIN_LEDGE = True
LIGHT_MERGE = dict(lmin=130, smax=40, k=2)   # cream juban / furoshiki
COL_MED = 5
DESPECKLE = 6
# abacus at the LEFT hip (FRONT + SIDE agree): erased, rebuilt by hand
ERASE = [[(263, 303), (306, 303), (306, 394), (263, 394)],
         [(870, 309), (960, 309), (960, 399), (870, 399)]]
ABACUS = dict(x=(48, 52), y=(3, 24), z=(25, 45))
FRAME = (128, 74, 40); BEAD = (72, 40, 24); ROD = (160, 120, 80)

HAIR_TOP_Z = 98
K = 20


def shape_hook(K_, occ, smp):
    a = ABACUS
    occ[a['x'][0]:a['x'][1] + 1, a['y'][0]:a['y'][1] + 1, a['z'][0]:a['z'][1] + 1] = True
    return occ


def props(K_, occ, col, smp):
    a = ABACUS
    x0, x1 = a['x']; y0, y1 = a['y']; z0, z1 = a['z']
    col[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = FRAME
    for z in range(z0 + 2, z1 - 1):
        for y in range(y0 + 2, y1 - 1):
            if (z - z0) % 4 == 2:
                col[x1, y, z] = BEAD if (y - y0) % 3 else ROD
            elif (z - z0) % 4 == 0:
                col[x1, y, z] = ROD
            else:
                col[x1, y, z] = (110, 64, 34)

if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
