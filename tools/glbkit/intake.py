#!/usr/bin/env python3
"""Inspect a character GLB and print a JSON intake report (no network)."""
from __future__ import annotations

import argparse
import json
import struct
from collections import defaultdict
from pathlib import Path

from parts import classify


def parse_glb(path: Path) -> dict:
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise SystemExit(f"not a GLB: {path}")
    off = 12
    json_chunk = None
    while off + 8 <= len(data):
        clen, ctype = struct.unpack_from("<I4s", data, off)
        off += 8
        chunk = data[off : off + clen]
        off += clen
        if ctype.rstrip(b"\x00") == b"JSON":
            json_chunk = json.loads(chunk)
    if not json_chunk:
        raise SystemExit("GLB missing JSON chunk")
    return json_chunk


def report(path: Path) -> dict:
    gltf = parse_glb(path)
    groups = defaultdict(list)
    for n in gltf.get("nodes", []):
        name = n.get("name") or ""
        if "mesh" in n:
            groups[classify(name)].append(name)
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "generator": (gltf.get("asset") or {}).get("generator"),
        "nodes": len(gltf.get("nodes", [])),
        "meshes": len(gltf.get("meshes", [])),
        "materials": [m.get("name") for m in gltf.get("materials", [])],
        "textures": len(gltf.get("textures", [])),
        "images": len(gltf.get("images", [])),
        "skins": len(gltf.get("skins", [])),
        "animations": [a.get("name") for a in gltf.get("animations", [])],
        "groups": {k: v for k, v in groups.items()},
        "has_skeleton": bool(gltf.get("skins")),
        "has_embedded_images": bool(gltf.get("images")),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("-o", "--out", default="")
    args = ap.parse_args()
    r = report(Path(args.glb))
    text = json.dumps(r, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
