"""Shared slot-layout rules for the layered dry shelf (s2b). Pure python, no Blender.

Shelf-local frame (voxel units): x runs left->right along the shelf, y = depth (front is -y, back is +y), z = up.
Board tops (z): ZB = 18 / 62 / 106.  Inner width between the side uprights = +-114.

Each board has 8 slots: 4 FRONT + 4 BACK.  Capacity 4 / 8 / 12 = front row of board 0 / boards 0-1 / boards 0-2, 24 = + all back slots.
"""
import math
GY = -30                      # default front slot-centre depth
FRONT = -41.0                 # front limit of a good (board front edge)
INNER = 114.0                 # inner half-width between the uprights
PITCH = 60                    # slot pitch along x (front row and back line)
ZB = [18, 62, 106]
XF = [-90, -30, 30, 90]       # front row x
XB_LOWER = [-99, -60, 0, 60]  # back row x on boards 0,1 for narrow goods ("gap layout"; 4th slot at the left end, -99)
BACK_DY = 12.0                # back gap-slot depth = front y + 12
TOP_Y_MIN = 4.0               # back line on the top board / for wide goods is at least y = 4
NARROW_MAX_W = 30.0           # gap layout needs |-99| + W/2 <= 114  ->  W <= 30
CAPACITIES = [4, 8, 12, 24]
# fill order: front rows first (bottom board up, left->right), then back rows (bottom board up, left->right). (board, row, slot)
FILL_ORDER = [(b, 'front', i) for b in range(3) for i in range(4)] + [(b, 'back', i) for b in range(3) for i in range(4)]

def even_up(v): return float(2 * math.ceil(v / 2))

def sku_layout(W, D):
    """W,D = scaled footprint width/depth (voxel). Returns dict with y values and per-board slot lists [(row, slot, x, y)] (8 per board)."""
    yf = float(GY)
    if yf - D / 2 < FRONT: yf = even_up(FRONT + D / 2)          # keep the front face on the board
    ygap = yf + BACK_DY
    yend = even_up(max(ygap, yf + D + 0.5))                       # fully behind a front item that overlaps it in x
    ytop = max(TOP_Y_MIN, yend)
    narrow = W <= NARROW_MAX_W and min(b - a for a, b in zip(XB_LOWER, XB_LOWER[1:])) >= W
    x0 = math.floor(INNER - W / 2 - 3 * PITCH)                    # back line pushed right as far as the right upright allows
    line = [x0 + PITCH * k for k in range(4)]
    boards = []
    for b in range(3):
        front = [('front', i, x, yf) for i, x in enumerate(XF)]
        if b == 2 or not narrow:
            back = [('back', i, x, ytop) for i, x in enumerate(line)]
        else:
            back = [('back', i, x, yend if any(abs(x - xf) < W for xf in XF) else ygap) for i, x in enumerate(XB_LOWER)]
        boards.append(front + back)
    return {'yf': yf, 'ygap': ygap, 'yend': yend, 'ytop': ytop, 'back_layout_lower': 'gap' if narrow else 'line', 'boards': boards}
