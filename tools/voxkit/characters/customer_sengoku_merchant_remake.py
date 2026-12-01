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
# abacus at the LEFT hip (FRONT + SIDE agree): erased, rebuilt by hand.
# The old SIDE box (870,309)-(960,399) also wiped the hanging arm, haori hem
# and the front of the hakama; the handmade solid y=(3,24) box then sat in
# front of the lower body as a brown wall. Keep the erase on the frame only,
# and build a thin hip-level frame with cream beads like the sheet.
ERASE = [[(266, 314), (304, 314), (304, 386), (266, 386)],
         [(876, 318), (918, 318), (918, 386), (876, 386)]]
ABACUS = dict(x=(46, 53), y=(1, 9), z=(26, 44))
FRAME = (145, 85, 40); BEAD = (228, 205, 165); ROD = (160, 120, 80)

HAIR_TOP_Z = 98
K = 20


def _abacus_voxels():
    """Thin hip-level frame: backboard, open front and outer side, cream beads."""
    import numpy as np
    a = ABACUS
    x0, x1 = a['x']; y0, y1 = a['y']; z0, z1 = a['z']
    W, D, H = GRID
    frame = np.zeros((W, D, H), bool)
    beads = np.zeros((W, D, H), bool)
    rods = np.zeros((W, D, H), bool)
    # four corner posts + top / bottom / mid rails
    for x in (x0, x1):
        for y in (y0, y1):
            frame[x, y, z0:z1 + 1] = True
    for z in (z0, z1, (z0 + z1) // 2):
        frame[x0:x1 + 1, y0, z] = True
        frame[x0:x1 + 1, y1, z] = True
        frame[x0, y0:y1 + 1, z] = True
        frame[x1, y0:y1 + 1, z] = True
    # backboard (far y) so the front view is not a hole to the backdrop
    frame[x0 + 1:x1, y1, z0 + 1:z1] = True
    # inner board toward the body, leaving side windows open at x1
    frame[x0, y0 + 1:y1, z0 + 1:z1] = True
    # 2 columns (x) x 3 deep (y) x 3 rows (z) of cream beads
    zs = (z0 + 4, (z0 + z1) // 2, z1 - 4)
    ys = tuple(range(y0 + 1, y1, 2))
    xs = (x0 + 2, x1 - 2)
    for x in xs:
        for y in ys:
            for z in zs:
                beads[x, y, z] = True
                if y + 1 < y1:
                    rods[x, y + 1, z] = True
    return frame, beads, rods


def shape_hook(K_, occ, smp):
    frame, beads, rods = _abacus_voxels()
    occ[frame | beads | rods] = True
    return occ


def props(K_, occ, col, smp):
    frame, beads, rods = _abacus_voxels()
    col[frame] = FRAME
    col[rods] = ROD
    col[beads] = BEAD


if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
