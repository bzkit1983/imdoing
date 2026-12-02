#!/usr/bin/env python3
"""Detect canvas-edge clipping and disconnected (detached) components.

Inspects every frame of every (anim, facing) set — 13 × 16 = 208 sets,
41 × 16 = 656 frames for a full pack.

Usage:
  python3 tools/glbkit/check_frames.py --raw /tmp/glbkit-alan_glb-soft --id alan_glb --ss 3
  python3 tools/glbkit/check_frames.py --sprites godot/game/art/sprites --id alan_glb
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
import constants as C  # noqa: E402


def _load(path: Path, ss: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if ss > 1 and im.size[0] == C.CANVAS_W * ss:
        im = im.resize((C.CANVAS_W, C.CANVAS_H), Image.BOX)
    return im


def _alpha(im: Image.Image, cutoff: int = 128):
    return im.split()[-1].point(lambda a: 255 if a >= cutoff else 0)


def _bbox_flags(im: Image.Image, cutoff: int = 128) -> list[str]:
    a = _alpha(im, cutoff)
    bb = a.getbbox()
    if not bb:
        return ["empty"]
    flags = []
    w, h = im.size
    # Only meaningful on full-canvas (uncropped) frames.
    if im.size == (C.CANVAS_W, C.CANVAS_H):
        if bb[0] <= 0:
            flags.append("left")
        if bb[1] <= 0:
            flags.append("top")
        if bb[2] >= w:
            flags.append("right")
        if bb[3] >= h:
            flags.append("bottom")
    return flags


def _components(im: Image.Image, cutoff: int = 128, min_area: int = 8) -> list[int]:
    """4-connected components on the hard-alpha mask; returns areas >= min_area."""
    a = _alpha(im, cutoff)
    w, h = a.size
    pix = a.load()
    seen = bytearray(w * h)
    areas = []
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if seen[i] or pix[x, y] == 0:
                continue
            stack = [(x, y)]
            seen[i] = 1
            area = 0
            while stack:
                cx, cy = stack.pop()
                area += 1
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if not seen[j] and pix[nx, ny]:
                            seen[j] = 1
                            stack.append((nx, ny))
            if area >= min_area:
                areas.append(area)
    areas.sort(reverse=True)
    return areas


def _iter_frames(raw: Path | None, sprites: Path | None, char_id: str, ss: int):
    for anim, frames in C.POSES.items():
        for k in range(C.FACINGS):
            for fi in range(len(frames)):
                name = f"{char_id}_{anim}_{k}_{fi}.png"
                path = None
                kind = None
                if raw is not None:
                    for cand in (raw / "raw" / name, raw / name):
                        if cand.exists():
                            path, kind = cand, "raw"
                            break
                if path is None and sprites is not None:
                    cand = sprites / name
                    if cand.exists():
                        path, kind = cand, "crop"
                if path is None:
                    yield anim, k, fi, None, None, kind
                    continue
                im = _load(path, ss if kind == "raw" else 1)
                yield anim, k, fi, im, path, kind


def check(raw: Path | None, sprites: Path | None, char_id: str, ss: int,
          min_area: int = 8) -> dict:
    clip_frames = []
    det_frames = []
    missing = []
    n = 0
    n_empty = 0
    sets = defaultdict(lambda: {"clip": False, "detach": False, "empty": False, "missing": False})
    kinds = set()
    for anim, k, fi, im, path, kind in _iter_frames(raw, sprites, char_id, ss):
        key = (anim, k)
        if im is None:
            missing.append((anim, k, fi))
            sets[key]["missing"] = True
            continue
        kinds.add(kind)
        n += 1
        flags = _bbox_flags(im)
        if "empty" in flags:
            n_empty += 1
            sets[key]["empty"] = True
            continue
        if flags:
            clip_frames.append((anim, k, fi, flags))
            sets[key]["clip"] = True
        areas = _components(im, min_area=min_area)
        if len(areas) > 1:
            det_frames.append((anim, k, fi, areas[:6]))
            sets[key]["detach"] = True

    n_sets = C.FACINGS * len(C.POSES)
    n_clip_sets = sum(1 for v in sets.values() if v["clip"])
    n_det_sets = sum(1 for v in sets.values() if v["detach"])
    report = {
        "id": char_id,
        "source": sorted(kinds),
        "frames_checked": n,
        "frame_sets": n_sets,
        "missing_frames": len(missing),
        "empty_frames": n_empty,
        "clip_frames": len(clip_frames),
        "clip_sets": n_clip_sets,
        "detach_frames": len(det_frames),
        "detach_sets": n_det_sets,
        "clip_examples": [
            {"anim": a, "k": k, "fi": fi, "edges": f} for a, k, fi, f in clip_frames[:40]
        ],
        "detach_examples": [
            {"anim": a, "k": k, "fi": fi, "areas": ar} for a, k, fi, ar in det_frames[:40]
        ],
        "clip_by_anim": _tally(clip_frames),
        "detach_by_anim": _tally(det_frames),
    }
    return report


def _tally(rows):
    d = defaultdict(int)
    for r in rows:
        d[r[0]] += 1
    return dict(d)


def main() -> int:
    ap = argparse.ArgumentParser(description="Check GLB bake frames for clipping and detached limbs")
    ap.add_argument("--raw", default="", help="Directory containing raw/ uncropped frames")
    ap.add_argument("--sprites", default="", help="Cropped sprite directory (clip checks skipped unless raw)")
    ap.add_argument("--id", default="alan_glb")
    ap.add_argument("--ss", type=int, default=C.SUPERSAMPLE)
    ap.add_argument("--min-area", type=int, default=8)
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()
    raw = Path(args.raw) if args.raw else None
    sprites = Path(args.sprites) if args.sprites else None
    if raw is None and sprites is None:
        raise SystemExit("pass --raw and/or --sprites")
    report = check(raw, sprites, args.id, args.ss, min_area=args.min_area)
    print(json.dumps(report, indent=2))
    print(
        f"SUMMARY sets={report['frame_sets']} frames={report['frames_checked']} "
        f"clip_frames={report['clip_frames']} clip_sets={report['clip_sets']} "
        f"detach_frames={report['detach_frames']} detach_sets={report['detach_sets']} "
        f"missing={report['missing_frames']}",
        flush=True,
    )
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
