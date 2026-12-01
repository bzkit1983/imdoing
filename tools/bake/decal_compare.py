#!/usr/bin/env python3
"""Render before/after 16-facing sheets (and optional close-ups) for face-decal pilots.

  python3 tools/bake/decal_compare.py thief_remake thief_sengoku_remake --out /tmp/side-face-compare
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TOOLS = Path(__file__).resolve().parents[1]
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "bake"))

import voxel_rig_bake as bake  # noqa: E402
import face_decals  # noqa: E402

SHEETS = {
    "thief_remake": REPO / "docs/concepts/elite-apose/16_thief_apose.jpg",
    "thief_sengoku_remake": REPO / "docs/concepts/elite-apose/17_thief_sengoku_apose.jpg",
    "player_remake": REPO / "docs/concepts/elite-apose/0_protagonist_apose.jpg",
}
# (left, top, right, bottom) of the SIDE head on the 1152x864 sheet
SIDE_CROPS = {
    "thief_remake": (830, 40, 1070, 280),
    "thief_sengoku_remake": (830, 40, 1070, 280),
    "player_remake": (790, 20, 1030, 260),
}
FRONT_CROPS = {
    "thief_remake": (95, 40, 345, 280),
    "thief_sengoku_remake": (95, 40, 345, 280),
    "player_remake": (85, 20, 325, 260),
}


def _font(size: int):
    for p in (
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_facing(char_id: str, k: int, pose: dict, with_decals: bool) -> Image.Image:
    im, _ax, _ay = bake.render_frame(char_id, pose, k, crop=False)
    if with_decals:
        im = face_decals.apply(char_id, im, bake._head_xy(char_id, pose, k), k)
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _label(draw: ImageDraw.ImageDraw, xy, text, font, fill=(255, 255, 255, 255)):
    draw.text(xy, text, font=font, fill=fill)


def row_of_facings(char_id: str, pose: dict, with_decals: bool, scale: int = 2) -> Image.Image:
    ims = [render_facing(char_id, k, pose, with_decals) for k in range(16)]
    pad = 6
    cell_w = max(i.width for i in ims) * scale
    cell_h = max(i.height for i in ims) * scale
    label_h = 16
    sheet = Image.new("RGBA", (16 * (cell_w + pad) + pad, cell_h + label_h + pad * 2), (36, 36, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = _font(12)
    x = pad
    for k, im in enumerate(ims):
        r = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        # foot-align
        px = x + (cell_w - r.width) // 2
        py = pad + label_h + (cell_h - r.height)
        sheet.alpha_composite(r, (px, py))
        _label(draw, (x + 2, 2), f"k={k}", font)
        x += cell_w + pad
    return sheet


def closeups(char_id: str, pose: dict, ks, scale: int = 4) -> Image.Image:
    cols = []
    font = _font(14)
    for k in ks:
        before = render_facing(char_id, k, pose, False)
        after = render_facing(char_id, k, pose, True)
        # crop to head: top 45% of the sprite
        def head(im):
            h = max(24, int(im.height * 0.45))
            return im.crop((0, 0, im.width, h))
        b, a = head(before), head(after)
        b = b.resize((b.width * scale, b.height * scale), Image.NEAREST)
        a = a.resize((a.width * scale, a.height * scale), Image.NEAREST)
        w = max(b.width, a.width) + 8
        h = b.height + a.height + 36
        col = Image.new("RGBA", (w, h), (36, 36, 40, 255))
        col.alpha_composite(b, ((w - b.width) // 2, 18))
        col.alpha_composite(a, ((w - a.width) // 2, b.height + 32))
        d = ImageDraw.Draw(col)
        _label(d, (4, 1), f"k={k}  without", font)
        _label(d, (4, b.height + 16), f"k={k}  with decals", font)
        cols.append(col)
    pad = 8
    W = sum(c.width for c in cols) + pad * (len(cols) + 1)
    H = max(c.height for c in cols) + pad * 2
    sheet = Image.new("RGBA", (W, H), (30, 30, 34, 255))
    x = pad
    for c in cols:
        sheet.alpha_composite(c, (x, pad))
        x += c.width + pad
    return sheet


def sheet_refs(char_id: str, size=280) -> Image.Image:
    src = SHEETS.get(char_id)
    if not src or not src.exists():
        return Image.new("RGBA", (size * 2 + 24, size + 24), (36, 36, 40, 255))
    im = Image.open(src).convert("RGBA")
    front = im.crop(FRONT_CROPS[char_id]).resize((size, size), Image.LANCZOS)
    side = im.crop(SIDE_CROPS[char_id]).resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size * 2 + 36, size + 28), (36, 36, 40, 255))
    out.alpha_composite(front, (8, 20))
    out.alpha_composite(side, (size + 24, 20))
    d = ImageDraw.Draw(out)
    font = _font(14)
    _label(d, (8, 2), "design sheet FRONT", font)
    _label(d, (size + 24, 2), "design sheet SIDE (no side eye in the sheet itself)", font)
    return out


def compose_report(char_id: str, out_dir: Path, anim: str = "idle", fi: int = 0) -> None:
    pose = bake.POSES[anim][fi]
    out_dir.mkdir(parents=True, exist_ok=True)
    before = row_of_facings(char_id, pose, False)
    after = row_of_facings(char_id, pose, True)
    refs = sheet_refs(char_id)
    font = _font(18)
    pad = 12
    title_h = 28
    W = max(before.width, after.width, refs.width) + pad * 2
    H = title_h * 3 + before.height + after.height + refs.height + pad * 5
    page = Image.new("RGBA", (W, H), (24, 24, 28, 255))
    d = ImageDraw.Draw(page)
    y = pad
    _label(d, (pad, y), f"{char_id}  {anim}[{fi}]  WITHOUT face decals", font)
    y += title_h
    page.alpha_composite(before, (pad, y)); y += before.height + pad
    _label(d, (pad, y), f"{char_id}  {anim}[{fi}]  WITH face decals + touch-up", font)
    y += title_h
    page.alpha_composite(after, (pad, y)); y += after.height + pad
    _label(d, (pad, y), "Design sheet reference", font)
    y += title_h
    page.alpha_composite(refs, (pad, y))
    path = out_dir / f"{char_id}_{anim}_16way_compare.png"
    page.convert("RGB").save(path, quality=95)
    print("wrote", path)

    zooms = closeups(char_id, pose, [3, 4, 5, 11, 12, 13])
    zpath = out_dir / f"{char_id}_{anim}_side_closeup.png"
    zooms.convert("RGB").save(zpath, quality=95)
    print("wrote", zpath)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--out", type=Path, default=Path("out/bake/decal_compare"))
    ap.add_argument("--anim", default="idle")
    ap.add_argument("--frame", type=int, default=0)
    a = ap.parse_args(argv)
    # compare script must project anchors even if a bake ran with --no-decals
    bake.SKIP_FACE_DECALS = False
    for cid in a.ids:
        compose_report(cid, a.out, a.anim, a.frame)


if __name__ == "__main__":
    main()
