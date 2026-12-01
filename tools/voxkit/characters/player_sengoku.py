"""Character config: player_sengoku (戰國主角 Sengoku protagonist).

Sheet: docs/concepts/elite-apose/14_protagonist_sengoku_apose.jpg (1152x864 narrow A-pose).
Built with voxkit.sheetnpc.
"""
import os
from voxkit.paths import sheet_path
from voxkit import sheetnpc

NAME, VERSION = 'player_sengoku', ''
SHEET = sheet_path('14_protagonist_sengoku_apose.jpg')
S = 510.0 / 132.0
GRID = (72, 60, 132)
CXV = 36.0
FRONT = dict(cx=207.5, ground=517.0)
BACK = dict(cx=576.5, ground=517.0)
SIDE = dict(front=850.0, yoff=3.0, ground=517.0)
TITLE_ZH = '戰國主角 Sengoku protagonist'
FRONT['cx'] = 203.0               # face centre; body centre 205.5
BACK['cx'] = 577.0
HEAD_Z = 88
TORSO_Z = (30, 88)
LEG_Z = 30
YF = 11
FACE_X = (17, 54)
REGION_X = (20, 51)               # ears outside the flat face plane
FACE_ZR = (89, 107)                # skin below the headband
CHEEK_BACK = 27
SKIN_REF = (236, 182, 145)
HAIR_REFS = [(38, 23, 14), (62, 42, 32), (50, 33, 22), (78, 54, 40)]
HAIR_Z0 = 93
ARMS = dict(z=(38, 84), r=5.0)
SIDE_SKIN = [(10, 27, 88, 106)]
LEG_GAP = (26, 1)
FEET = dict(z1=6, src=9, grow=1, toe=1)          # ground shadow under the sandals
MASK_EDGE = True
# staff (unbladed wooden club, cloth-wrapped grip): sheet BACK fixed on main 8e30b590 (top over the LEFT shoulder)
ERASE = [[(284, 126), (338, 126), (338, 224), (302, 224), (284, 200)],
         ((602, 368, 468, 140), 34),
         ((1000, 282, 1068, 150), 32)]
BAT = dict(p0=(29.0, 47.0, 39.0), p1=(63.0, 56.0, 95.0), r=1.8, tape=0.30, knob=1.6,
           wood=(134, 86, 50), tape_c=(228, 222, 210), knob_c=(110, 68, 40))

FLUSH_ABOVE = 8
HAIR_TOP_Z = 116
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
