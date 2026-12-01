"""Character config: customer_sengoku_civilian_remake (安土桃山平民 Civilian).

Sheet: docs/concepts/elite-apose/12_sengoku_civilian_apose.jpg (1152x864 narrow A-pose).
Built with voxkit.sheetnpc.
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'customer_sengoku_civilian_remake', ''
SHEET = sheet_path('12_sengoku_civilian_apose.jpg')
S = 449.0 / 117.0
GRID = (63, 48, 117)
CXV = 31.5
FRONT = dict(cx=224.5, ground=497.0)
BACK = dict(cx=588.0, ground=497.0)
SIDE = dict(front=866.0, yoff=3.0, ground=497.0)
TITLE_ZH = '安土桃山平民 Civilian'
FRONT['cx'] = 221.6               # eyes centre; legs centre 224.5
BACK['cx'] = 587.5
HEAD_Z = 75
TORSO_Z = (30, 75)
LEG_Z = 30
YF = 7
FACE_X = (16, 49)
FACE_ZR = (75, 94)
CHEEK_BACK = 20
SKIN_REF = (234, 188, 155)
HAIR_REFS = [(64, 45, 38), (40, 31, 24), (55, 38, 30), (80, 58, 46)]
HAIR_Z0 = 78
ARMS = dict(z=(38, 71), r=4.5)
SIDE_SKIN = [(6, 19, 75, 91)]

FLUSH_ABOVE = 8
HEAD_SIDE = dict(nmin=0.3, hair=True, skin=[(7, 13, 85, 90)])  # side surface = sheet SIDE (eye box stays skin)
FACE_FILL_Y = 19                  # flat cheek wall back to the ear (SIDE ear at y 20-22)
CHIN_LEDGE = True
ROUND_P = (2.8, 2.5, 2.6)        # rounder kimono; head stays 2.6
# beige kimono is mid-luma / mid-sat: the default lmin=130,smax=40 catches nothing
LIGHT_MERGE = dict(lmin=110, smax=60, k=2)
COL_MED = 5                      # flatter clothes sampling (less cube-line grain)

HAIR_TOP_Z = 102
K = 18

if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
    # Eyes: sheet whites (and the dark inner outline) were clustered into K
    # (muddy brown 92,78,69) or missed entirely, so the left eye had almost
    # no white and the right white did not run the full height. Re-author
    # those face cells to B (eye white) and C (iris / dark outline) to match
    # the sheet: tall black iris, distinct outer white, thin dark outline.
    for z in (83, 84, 85, 86, 87):
        FEAT_CELLS[(22, z)] = 'B'          # left eye outer white
        FEAT_CELLS[(26, z)] = 'C'          # left eye inner outline (sheet ~black)
        FEAT_CELLS[(41, z)] = 'B'          # right eye white, full height
        FEAT_CELLS[(42, z)] = 'B'
    FEAT_CELLS[(21, 84)] = 'B'
    FEAT_CELLS[(21, 85)] = 'B'
    FEAT_CELLS[(43, 83)] = 'B'
    FEAT_CELLS[(43, 84)] = 'B'
    FEAT_CELLS[(43, 85)] = 'B'
