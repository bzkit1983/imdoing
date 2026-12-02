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
    'restock_frozen': dict(glb='restock_frozen_empty', src=(1.2260, 0.9940, 0.9000), dst=(256, 256, 144)),
    'restock_ice': dict(glb='restock_ice_empty', src=(2.6000, 2.0800, 1.8600), dst=(256, 256, 144)),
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
    """Front rows first (bottom board up, left->right), then back rows. Selling removes from the END."""
    n_b = FROZEN['BOARDS'] if fx == 'shelf_frozen' else ICE['BOARDS']
    per = FROZEN['SLOTS_PER_ROW'] if fx == 'shelf_frozen' else ICE['SLOTS_PER_ROW']
    seq = [(b, 'front', i) for b in range(n_b) for i in range(per)] + [(b, 'back', i) for b in range(n_b) for i in range(per)]
    return [{'n': k + 1, 'board': b, 'row': r, 'slot': i} for k, (b, r, i) in enumerate(seq)]

# restock racks (static sprites; box slots are data for the later stack layer): 3 boards, top 3x2 + two lower 3x1 = 12 boxes of 64x64x48
RESTOCK_BOX = (64, 64, 48)
RESTOCK_BOARDS = {   # board top z after scaling, boxes (cols, rows)
    'restock_frozen': dict(top_z=[28.0, 80.5, 135.4], under_z=[None, 65.6, 120.9]),
    'restock_ice': dict(top_z=[26.8, 80.4, 135.5], under_z=[None, 63.7, 118.8]),
}
RESTOCK_GRID = [(3, 1), (3, 1), (3, 2)]   # lower, middle, top
