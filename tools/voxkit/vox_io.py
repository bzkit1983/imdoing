"""MagicaVoxel .vox (version 150) reader / writer.

Chunks: MAIN > SIZE, XYZI, RGBA.  Palette: colour index i (1..255) is rgba[i-1].
Axes follow MagicaVoxel: x right, y depth, z up.  Our convention: character faces -Y (front = y 0).
"""
import struct
import numpy as np


def chunk(cid, content, children=b''):
    return cid + struct.pack('<ii', len(content), len(children)) + content + children


def read_vox(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'VOX ', 'bad magic'
    ver = struct.unpack('<i', data[4:8])[0]
    assert data[8:12] == b'MAIN'
    n, c = struct.unpack('<ii', data[12:20])
    p = 20 + n; end = p + c
    out = {'version': ver}
    while p < end:
        cid = data[p:p + 4]; n, c = struct.unpack('<ii', data[p + 4:p + 12]); body = data[p + 12:p + 12 + n]
        if cid == b'SIZE':
            out['size'] = struct.unpack('<iii', body)
        elif cid == b'XYZI':
            k = struct.unpack('<i', body[:4])[0]
            out['voxels'] = [struct.unpack('<BBBB', body[4 + 4 * i:8 + 4 * i]) for i in range(k)]
        elif cid == b'RGBA':
            out['rgba'] = [tuple(body[4 * i:4 * i + 4]) for i in range(256)]
        p += 12 + n + c
    assert p == end, 'chunk sizes inconsistent'
    return out


def write_vox_indexed(path, grid, palette):
    """Generic VOX 150 writer (reused by the HD build).
    grid: int array (X, Y, Z), 0 = empty, 1..255 = palette index.
    palette: list of (r, g, b) for indices 1..len(palette)."""
    xs, ys, zs = np.nonzero(grid)
    cols = grid[xs, ys, zs].astype(np.uint8)
    xyzi = struct.pack('<i', len(xs)) + np.stack(
        [xs.astype(np.uint8), ys.astype(np.uint8), zs.astype(np.uint8), cols], 1).tobytes()
    rgba = bytearray()
    for i in range(1, 257):
        if i <= len(palette):
            rgba += bytes((*[int(v) for v in palette[i - 1]], 255))
        else:
            rgba += bytes((0, 0, 0, 0))
    children = (chunk(b'SIZE', struct.pack('<iii', *grid.shape)) + chunk(b'XYZI', xyzi) +
                chunk(b'RGBA', bytes(rgba)))
    with open(path, 'wb') as f:
        f.write(b'VOX ' + struct.pack('<i', 150) + chunk(b'MAIN', b'', children))
    return len(xs)


def grid_from_vox(path):
    """Load a .vox (via read_vox) into (grid, palette list) for re-rendering."""
    v = read_vox(path)
    g = np.zeros(v['size'], dtype=np.int16)
    for x, y, z, c in v['voxels']:
        g[x, y, z] = c
    return g, [t[:3] for t in v['rgba']]
