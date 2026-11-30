"""Character config: player_remake (新主角 Protagonist).

Sheet: docs/concepts/elite-apose/0_protagonist_apose.jpg (1152x864 narrow A-pose).
Built with voxkit.sheetnpc.
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'player_remake', ''
SHEET = sheet_path('0_protagonist_apose.jpg')
S = 502.0 / 129.0
GRID = (69, 60, 129)
CXV = 34.5
FRONT = dict(cx=205.5, ground=513.0)
BACK = dict(cx=574.0, ground=513.0)
SIDE = dict(front=845.0, yoff=3.0, ground=513.0)
TITLE_ZH = '新主角 Protagonist'
FRONT['cx'] = 201.0               # face centre (eyes symmetric); body centre is 204
BACK['cx'] = 574.0
HEAD_Z = 86
TORSO_Z = (26, 86)
LEG_Z = 26
YF = 11                            # SIDE: beard / cheek front at y 10-11
FACE_X = (15, 54)
REGION_X = (18, 51)
FACE_ZR = (87, 112)
CHEEK_BACK = 26
SKIN_REF = (235, 182, 148)
HAIR_REFS = [(56, 40, 30), (64, 45, 34), (47, 34, 24), (80, 56, 42), (38, 27, 20)]
HAIR_Z0 = 93
ARMS = dict(z=(34, 82), r=4.5)
SIDE_SKIN = [(9, 26, 86, 104)]
FEET = dict(z1=11, src=14, grow=1, toe=2, shoe=(214, 204, 190), sole=(186, 176, 166), sole_z=1)
LEG_GAP = (22, 1)
MASK_EDGE = True
# bat (baseball bat with white tape): erased from every view and rebuilt by hand.  FRONT, SIDE and TOP put the
# knob over the LEFT shoulder; the sheet BACK view mirrors it (known sheet inconsistency, modelled by majority).
ERASE = [[(280, 132), (334, 132), (334, 214), (306, 214), (283, 192)],
         ((559, 368, 694, 142), 36),
         ((1003, 274, 1068, 148), 32)]
BAT = dict(p0=(31.0, 47.0, 38.0), p1=(60.0, 56.0, 94.0), r=1.8, tape=0.38, knob=1.6,
           wood=(150, 100, 62), tape_c=(226, 222, 212), knob_c=(110, 70, 42))

FLUSH_ABOVE = 8
HAIR_TOP_Z = 114
K = 20


def shape_hook(K_, occ, smp):
    m, t = K_.segment(occ.shape, BAT['p0'], BAT['p1'], BAT['r'])
    occ |= m
    return occ


def props(K_, occ, col, smp):
    import numpy as np
    m, t = K_.segment(occ.shape, BAT['p0'], BAT['p1'], BAT['r'])
    L = np.linalg.norm(np.subtract(BAT['p1'], BAT['p0']))
    col[m] = BAT['wood']
    col[m & (t > 1 - BAT['tape'])] = BAT['tape_c']
    col[m & (t > 1 - BAT['knob'] / L)] = BAT['knob_c']

if not os.environ.get('SHEETNPC_NOSETUP'):
    sheetnpc.setup(globals())
