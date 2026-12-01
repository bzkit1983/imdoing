#!/usr/bin/env python3
"""Unit tests for tools/bake/face_decals.py (no full character bake)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ImportError:
    # CI (G1) has no numpy/Pillow; skip like other optional-dep suites.
    print("skip test_face_decals.py (numpy/Pillow not installed; offline art tool)")
    raise SystemExit(0)

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS / "bake"))
import face_decals  # noqa: E402


class FaceDecalsTest(unittest.TestCase):
    def setUp(self):
        face_decals.clear_cache()

    def test_missing_config_returns_same_object(self):
        im = Image.new("RGBA", (8, 8), (10, 20, 30, 255))
        out = face_decals.apply("no_such_character", im, (4.0, 4.0), 4)
        self.assertIs(out, im)

    def test_stamps_and_clip(self):
        td = Path(tempfile.mkdtemp())
        d = td / "demo"
        d.mkdir()
        eye = Image.new("RGBA", (6, 5), (0, 0, 0, 0))
        px = eye.load()
        for x in range(1, 5):
            for y in range(1, 4):
                px[x, y] = (255, 255, 255, 255)
        px[2, 2] = (40, 30, 20, 255)
        eye.save(d / "side.png")
        (d / "decals.json").write_text(json.dumps({
            "id": "demo",
            "head_anchor": [0, 0, 0],
            "clip": "alpha",
            "facings": {
                "4": {"image": "side.png", "pivot": [2, 2], "ox": 0, "oy": 0},
            },
            "touchup": {
                "stamps": [
                    {"kind": "sideburn", "facings": [4], "color": [70, 40, 30], "ox": 3, "oy": -2},
                ]
            },
        }), encoding="utf-8")
        orig_root = face_decals.DECAL_ROOT
        try:
            face_decals.DECAL_ROOT = td
            face_decals.clear_cache()
            canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            # opaque disc around the anchor so clip keeps the decal
            a = np.array(canvas)
            a[10:22, 10:22] = (120, 90, 70, 255)
            canvas = Image.fromarray(a, "RGBA")
            before = canvas.tobytes()
            out = face_decals.apply("demo", canvas, (16.0, 16.0), 4)
            self.assertIsNot(out, canvas)
            self.assertEqual(canvas.tobytes(), before)  # input not mutated
            arr = np.array(out)
            # some white eye pixel should be present inside the opaque square
            whites = (arr[..., 0] > 250) & (arr[..., 3] == 255)
            self.assertTrue(int(whites.sum()) >= 4)
            # transparent pixels outside the original disc stay empty
            self.assertTrue((arr[0, 0] == 0).all())
            # facing without a layer is a no-op
            out8 = face_decals.apply("demo", canvas, (16.0, 16.0), 8)
            self.assertIs(out8, canvas)
        finally:
            face_decals.DECAL_ROOT = orig_root
            face_decals.clear_cache()


if __name__ == "__main__":
    unittest.main()
