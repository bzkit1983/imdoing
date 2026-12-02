"""Synthesize Godot 4 .import sidecars (uid + md5 of res:// path)."""
from __future__ import annotations

import hashlib
from pathlib import Path

TEMPLATE = """[remap]

importer="texture"
type="CompressedTexture2D"
uid="uid://{uid}"
path="res://.godot/imported/{name}-{digest}.ctex"
metadata={{
"vram_texture": false
}}

[deps]

source_file="res://art/sprites/{name}"
dest_files=["res://.godot/imported/{name}-{digest}.ctex"]

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=1
"""


def dest_digest(res_path: str) -> str:
    return hashlib.md5(res_path.encode("utf-8")).hexdigest()


def godot_uid(res_path: str) -> str:
    n = int.from_bytes(hashlib.sha1(res_path.encode("utf-8")).digest()[:8], "big")
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789"
    chars = []
    for _ in range(13):
        n, r = divmod(n, 36)
        chars.append(alphabet[r])
    return "".join(chars)


def write_png_import(png: Path) -> Path:
    name = png.name
    res = f"res://art/sprites/{name}"
    text = TEMPLATE.format(uid=godot_uid(res), name=name, digest=dest_digest(res))
    out = png.with_suffix(".png.import")
    out.write_text(text, encoding="utf-8")
    return out
