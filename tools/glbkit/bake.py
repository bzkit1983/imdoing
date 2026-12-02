#!/usr/bin/env python3
"""CLI: intake + Blender headless bake + crop/anchors/manifest/sidecars."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))

import constants as C  # noqa: E402
import sidecars  # noqa: E402

DEFAULT_BLENDER = os.environ.get("BLENDER", "/tmp/blender")


def _run_blender(glb: Path, raw_out: Path, char_id: str, style: str, height: float,
                 only: str, facings: str, ss: int, engine: str, blender: str,
                 yaw_sign: str = "") -> dict:
    script = _HERE / "blender_bake.py"
    raw_out.mkdir(parents=True, exist_ok=True)
    cmd = [
        blender, "-b", "-P", str(script), "--",
        "--glb", str(glb),
        "--out", str(raw_out),
        "--id", char_id,
        "--style", style,
        "--height", str(height),
        "--ss", str(ss),
        "--engine", engine,
    ]
    if only:
        cmd += ["--only", only]
    if facings:
        cmd += ["--facings", facings]
    if yaw_sign not in ("", None):
        cmd += ["--yaw-sign", str(yaw_sign)]
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, check=False)
    if r.returncode != 0:
        raise SystemExit(f"blender failed with exit {r.returncode}")
    meta_path = raw_out / "bake_meta.json"
    if not meta_path.exists():
        raise SystemExit(f"missing {meta_path}")
    return json.loads(meta_path.read_text(encoding="utf-8"))


def _downsample(im: Image.Image, ss: int) -> Image.Image:
    if ss <= 1:
        return im.convert("RGBA")
    w, h = im.size
    out = im.convert("RGBA").resize((w // ss, h // ss), Image.BOX)
    return out


def _hard_alpha(im: Image.Image, cutoff: int = 128) -> Image.Image:
    a = im.copy()
    px = a.load()
    w, h = a.size
    for y in range(h):
        for x in range(w):
            r, g, b, al = px[x, y]
            if al >= cutoff:
                px[x, y] = (r, g, b, 255)
            else:
                px[x, y] = (0, 0, 0, 0)
    return a


def _load_raw(raw_dir: Path, char_id: str, anim: str, k: int, fi: int, ss: int) -> Image.Image:
    p = raw_dir / "raw" / f"{char_id}_{anim}_{k}_{fi}.png"
    if not p.exists():
        p = raw_dir / f"{char_id}_{anim}_{k}_{fi}.png"
    if not p.exists():
        raise FileNotFoundError(p)
    return _hard_alpha(_downsample(Image.open(p), ss))


def finalize(raw_out: Path, dest: Path, char_id: str, meta: dict, only: set[str] | None,
             write_sidecars: bool, update_manifest: bool) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    ss = int(meta.get("ss", C.SUPERSAMPLE))
    fw = float(meta["fw"])
    fh = float(meta["fh"])
    disp = float(meta.get("disp", C.DISP))
    anchors_path = dest / "anchors.json"
    if anchors_path.exists():
        anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
    else:
        anchors = {}

    n_written = 0
    warnings = []
    for anim, frames in C.POSES.items():
        if only and anim not in only:
            continue
        for k in range(C.FACINGS):
            imgs = {}
            missing = False
            for fi in range(len(frames)):
                src = raw_out / "raw" / f"{char_id}_{anim}_{k}_{fi}.png"
                if not src.exists():
                    src = raw_out / f"{char_id}_{anim}_{k}_{fi}.png"
                if not src.exists():
                    missing = True
                    break
                imgs[fi] = _load_raw(raw_out, char_id, anim, k, fi, ss)
            if missing:
                continue
            boxes = [im.getbbox() for im in imgs.values() if im.getbbox()]
            if not boxes:
                warnings.append(f"{anim} k{k}: empty")
                continue
            x0 = max(0, min(b[0] for b in boxes) - 1)
            y0 = max(0, min(b[1] for b in boxes) - 1)
            any_im = next(iter(imgs.values()))
            x1 = min(any_im.width, max(b[2] for b in boxes) + 1)
            y1 = min(any_im.height, max(b[3] for b in boxes) + 1)
            if x0 == 0 or y0 == 0 or x1 == any_im.width or y1 == any_im.height:
                warnings.append(f"{char_id} {anim} k{k}: touches canvas edge")
            for fi, im in imgs.items():
                name = f"{char_id}_{anim}_{k}_{fi}.png"
                crop = im.crop((x0, y0, x1, y1))
                crop.save(dest / name, optimize=True)
                anchors[name[:-4]] = {
                    "ax": float(C.CANVAS_R - x0),
                    "ay": float(C.CANVAS_TOP - y0),
                    "fw": fw,
                    "fh": fh,
                    "hires": True,
                    "disp": disp,
                }
                if write_sidecars:
                    sidecars.write_png_import(dest / name)
                n_written += 1
            if anim == "idle":
                # static {id}_{k} = idle frame 0
                src = dest / f"{char_id}_idle_{k}_0.png"
                (dest / f"{char_id}_{k}.png").write_bytes(src.read_bytes())
                anchors[f"{char_id}_{k}"] = dict(anchors[f"{char_id}_idle_{k}_0"])
                if write_sidecars:
                    sidecars.write_png_import(dest / f"{char_id}_{k}.png")

    anchors_path.write_text(json.dumps(anchors, indent=2) + "\n", encoding="utf-8")

    if update_manifest:
        man_path = dest / "anim_manifest.json"
        man = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {"characters": {}, "sources": {}}
        ch = {}
        for anim, frames in C.POSES.items():
            if only and anim not in only:
                # keep existing entry if present
                if char_id in man.get("characters", {}) and anim in man["characters"][char_id]:
                    ch[anim] = man["characters"][char_id][anim]
                continue
            ch[anim] = {"frames": len(frames), "fps": int(C.ANIMS_FPS[anim]), "source": "glb_blender"}
        # if only was a subset and we already had a full pack, merge
        if only and char_id in man.get("characters", {}):
            merged = dict(man["characters"][char_id])
            merged.update(ch)
            ch = merged
        man.setdefault("characters", {})[char_id] = ch
        man.setdefault("sources", {})[char_id] = "glb_blender"
        man_path.write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")

    (dest / f"{char_id}_bake_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    for w in warnings:
        print("WARNING", w, flush=True)
    print(f"finalized {n_written} frames + statics → {dest}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Bake a character GLB to game sprites with Blender")
    ap.add_argument("--glb", required=True)
    ap.add_argument("--id", default="alan_glb")
    ap.add_argument("--style", default=C.DEFAULT_STYLE, choices=C.STYLES)
    ap.add_argument("--height", type=float, default=C.ALAN_GRID_H)
    ap.add_argument("--only", default="")
    ap.add_argument("--facings", default="")
    ap.add_argument("--ss", type=int, default=C.SUPERSAMPLE)
    ap.add_argument("--engine", default="EEVEE", choices=("EEVEE", "CYCLES"))
    ap.add_argument("--blender", default=DEFAULT_BLENDER)
    ap.add_argument("--raw-out", default="", help="Working dir for raw frames (default /tmp/glbkit-<id>)")
    ap.add_argument("--dest", default="", help="Sprite dest (default godot/game/art/sprites)")
    ap.add_argument("--no-sidecars", action="store_true")
    ap.add_argument("--no-manifest", action="store_true")
    ap.add_argument("--finalize-only", action="store_true", help="Skip blender; finalize an existing --raw-out")
    ap.add_argument(
        "--yaw-sign",
        default="",
        help="Z-yaw sign: -1 (alan_glb convention) or +1 (face movement). "
             "Empty = YAW_SIGN_BY_ID (player_glb=+1, else -1).",
    )
    args = ap.parse_args()

    raw_out = Path(args.raw_out) if args.raw_out else Path(f"/tmp/glbkit-{args.id}-{args.style}")
    dest = Path(args.dest) if args.dest else (_ROOT / "godot" / "game" / "art" / "sprites")
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    if not args.finalize_only:
        meta = _run_blender(
            Path(args.glb), raw_out, args.id, args.style, args.height,
            args.only, args.facings, args.ss, args.engine, args.blender,
            yaw_sign=args.yaw_sign,
        )
    else:
        meta = json.loads((raw_out / "bake_meta.json").read_text(encoding="utf-8"))

    finalize(
        raw_out, dest, args.id, meta,
        only=only or None,
        write_sidecars=not args.no_sidecars,
        update_manifest=not args.no_manifest,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
