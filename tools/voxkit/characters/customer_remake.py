"""Character config: customer_remake (普通客人, new-quality preview; live customer.vox untouched).

Sheet: docs/concepts/elite-apose/10_customer_apose.jpg (1152x864 narrow A-pose).
Height: hair top y=53 to sole / ground y=478 -> 425 px.  At the ~3.85 px face texel (Yayoi 3.883,
student 3.880, clerk_base 3.847) that is 110.4 voxels -> H = 111 (37 hair cubes), S = 425/111 = 3.829.
Built with voxkit.sheetnpc (hull + flat face plane + 3x3x3 hair cubes).
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'customer_remake', ''
SHEET = sheet_path('10_customer_apose.jpg')
S = 425.0 / 111.0
GRID = (60, 57, 111)
CXV = 30.0
FRONT = dict(cx=219.5, ground=478.0)
BACK = dict(cx=575.5, ground=478.0)
SIDE = dict(front=854.0, yoff=3.0, ground=478.0)
HEAD_Z = 72
TORSO_Z = (30, 72)
YF = 6                           # SIDE: face skin front at y 6 (bangs at y 3-5)
FACE_X = (13, 45)
FACE_ZR = (74, 95)
CHEEK_BACK = 13
SKIN_REF = (246, 192, 155)
HAIR_REFS = [(100, 62, 41), (107, 66, 43), (88, 55, 38), (120, 76, 50), (75, 47, 32)]
HAIR_Z0 = 48                     # long hair hangs to the shoulder blades
ARMS = dict(z=(36, 68), r=4.5)
SIDE_SKIN = [(4, 12, 74, 85)]
MASK_CLOSE = 0
FEET = dict(z1=10, src=14, grow=1, toe=2, shoe=(226, 222, 220), sole=(196, 192, 192), sole_z=1)   # white trainers (low contrast on the sheet)
LEG_GAP = (24, 1)
CROWN_Z = 96.0    # SIDE sheet draws an eye; profile stays skin
FRONT["cx"] = 216.0
TITLE_ZH = '普通客人 Customer'

HEAD_SIDE = dict(nmin=0.3, hair=True, skin=[(7, 12, 88, 92)])  # side surface = sheet SIDE (eye box stays skin)
FACE_FILL_Y = 20                  # flat cheek wall back to the ear (SIDE ear at y 21-23)
CHIN_LEDGE = True
FEAT_NOT = [(13, 17, 86, 95), (44, 46, 86, 95)]   # side hair at the face edge is hair, not features
ROUND_P = (2.8, 2.5, 2.6)        # rounder torso; head stays 2.6

HAIR_TOP_Z = 97
K = 22

if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
