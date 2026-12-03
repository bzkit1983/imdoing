"""Shared constants for the cold-chain fixtures (frozen cabinet, ice chest, restock racks, boxes).
Pure python (no Blender). Units: voxel, 128 voxel = 64 px = 1 tile, 0.5 px / voxel.
Fixture-local frame: x left->right, y depth (front = -y, back = +y), z up, origin = footprint centre on the floor.
Source GLBs are Rodin exports (docs/concepts/cold-fixtures/src_glb/*.glb); Rodin ignored the bbox, so each axis is scaled to the envelope below.
"""
import math

# (source bbox used for scaling in glTF units) -> (target voxel size).  x/y/z are scaled independently.
FIXTURES = {
    # id              glb                   src (x, y, z)             target (x, y, z)
    'shelf_frozen': dict(glb='shelf_frozen_empty', src=(0.9149, 0.4909, 1.2274), dst=(256, 128, 307)),
    # ice chest: x = collar width, y = collar depth, z = casing top (front wall) -> 64 voxel = 0.5 tile
    'shelf_ice': dict(glb='shelf_ice_empty', src=(0.3000, 0.1640, 0.1800), dst=(256, 128, 64)),
    'restock_frozen': dict(glb='restock_frozen_empty', src=(1.2260, 0.9940, 0.9000), dst=(256, 256, 192)),
    'restock_ice': dict(glb='restock_ice_empty', src=(2.6000, 2.0800, 1.8600), dst=(256, 256, 192)),
    'box_frozen': dict(glb='box_frozen', src=(0.3038, 0.3038, 0.2635), dst=(64, 64, 48)),
    'box_ice': dict(glb='box_ice', src=(0.2381, 0.2381, 0.2072), dst=(64, 64, 48)),
}

# ---- layered shelves (runtime: scripts/layered_shelf.gd, model_base = shelf_frozen / shelf_ice)
# Frozen cabinet: 3 boards x (4 front + 4 back) = 24.  Board tops measured on the GLB after scaling (z = 0.405 / 0.651 / 0.891 gltf).
FROZEN = dict(
    ZB=[101.0, 163.0, 223.0],
    X=[-78, -26, 26, 78],            # inside the side linings (+-95.4); nothing on the centre mullion x = 0
    Y_FRONT=-15.5, Y_BACK=28.5,      # row pitch 44; deck spans y -37..+55
    BOARDS=3, ROWS=('front', 'back'), SLOTS_PER_ROW=4,
)
# Ice chest (0.5-tile front wall = 64 voxel): 2 trays x 2 rows x 6 columns (3 per compartment) = 24.  Tray tops: lower = grid lands 27, upper 49.
ICE = dict(
    ZB=[27.0, 49.0],
    X=[[-84, -54, -24, 24, 54, 84], [-72, -42, -12, 12, 42, 72]],   # upper tray staggered by 12 so it sits between the lower goods
    Y_FRONT=-20.0, Y_BACK=20.0,
    BOARDS=2, ROWS=('front', 'back'), SLOTS_PER_ROW=6,
)
CAPACITIES = [4, 8, 12, 24]
FROZEN_SKUS = ['drink', 'milk', 'soda']
ICE_SKUS = ['icecream', 'meat', 'rice']
GOODS_ALL = ['can', 'snack', 'soda', 'icecream', 'cup', 'drink', 'milk', 'rice', 'meat']

def slots(fx):
    """[(board, row, slot, x, y)] for a layered fixture ('shelf_frozen' | 'shelf_ice')."""
    out = []
    if fx == 'shelf_frozen':
        for b in range(FROZEN['BOARDS']):
            for r, y in (('front', FROZEN['Y_FRONT']), ('back', FROZEN['Y_BACK'])):
                out += [(b, r, i, x, y) for i, x in enumerate(FROZEN['X'])]
    else:
        for b in range(ICE['BOARDS']):
            for r, y in (('front', ICE['Y_FRONT']), ('back', ICE['Y_BACK'])):
                out += [(b, r, i, x, y) for i, x in enumerate(ICE['X'][b])]
    return out

def zb(fx): return FROZEN['ZB'] if fx == 'shelf_frozen' else ICE['ZB']

def fill_order(fx):
    """Frozen: front rows first (1..12), then back (13..24). Ice: back rows first (1..12), then front (13..24) so 13..24 are visible at 45 deg. Selling removes from the END."""
    n_b = FROZEN['BOARDS'] if fx == 'shelf_frozen' else ICE['BOARDS']
    per = FROZEN['SLOTS_PER_ROW'] if fx == 'shelf_frozen' else ICE['SLOTS_PER_ROW']
    rows = ('back', 'front') if fx == 'shelf_ice' else ('front', 'back')
    seq = [(b, r, i) for r in rows for b in range(n_b) for i in range(per)]
    return [{'n': k + 1, 'board': b, 'row': r, 'slot': i} for k, (b, r, i) in enumerate(seq)]

# restock racks (static sprites; box slots are data for the later stack layer): 3 boards, top 3x2 + two lower 3x1 = 12 boxes of 64x64x48
RESTOCK_BOX = (64, 64, 48)
RESTOCK_BOARDS = {   # board top z after scaling (H=192), z under the next board; the frozen crown deck is hidden at bake time -> level 3 is a virtual surface
    'restock_frozen': dict(top_z=[37.3, 107.3, 180.5], under_z=[None, 87.5, 161.3], real=[True, True, False]),
    'restock_ice': dict(top_z=[35.7, 107.2, 180.7], under_z=[None, 85.0, 158.3], real=[True, True, True]),
}
# meshes removed at bake time (Blender object-name prefixes).  Jackson's choice (GB-56): the back/top panels hid the boxes at the 45 deg camera.
HIDE = {
    'restock_ice': ['Rear closure', 'Left end wall', 'Right end wall'],
    'restock_frozen': ['Crown deck'],
}
RESTOCK_BOX_X = (-66, 0, 66)
# box rows (y centre of each row of 3) per level, bottom -> top.  At the 45 deg camera a level that has a board above it only shows its
# FRONT row (the board above hides everything deeper than ~50 voxel), so the covered levels are front-flush (front face at y = -123).
# The top level has nothing above it and gets two rows.  Frozen: the crown deck is gone, so its middle board is the top level.
RESTOCK_BOX_ROWS = {
    'restock_frozen': [[-91], [-91, -27]],
    'restock_ice': [[-91], [-91], [-91, -27]],
}

# box capacity per rack = 3 columns x rows over all levels.  Jackson (GB-56): restock_frozen keeps 2 boards -> max 9; restock_ice keeps 3 -> 12.
RESTOCK_CAPACITY = {fx: len(RESTOCK_BOX_X) * sum(len(r) for r in rows) for fx, rows in RESTOCK_BOX_ROWS.items()}
