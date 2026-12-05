#!/usr/bin/env python3
"""Dev tool: screenshots of the D-route 3D view (docs/alpha/art-route-d-3d-view.md).

Needs GODOT=<binary> and a display (wrap with `xvfb-run -a` on Linux). Not part of CI.
Shots land in the Godot user dir under view3d_shots/.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "godot" / "game"


def main() -> int:
	binary = os.environ.get("GODOT")
	if not binary:
		print("set GODOT=<godot binary>")
		return 1
	src = ROOT / "tools" / "view3d_shot.gd"
	dest = GAME / "scripts" / "_tmp_view3d_shot.gd"
	scene = GAME / "scenes" / "_tmp_view3d_shot.tscn"
	dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
	scene.write_text(
		'[gd_scene load_steps=2 format=3]\n\n'
		'[ext_resource type="Script" path="res://scripts/_tmp_view3d_shot.gd" id="1"]\n\n'
		'[node name="Shot" type="Node"]\n'
		'script = ExtResource("1")\n',
		encoding="utf-8",
	)
	try:
		args = [binary, "--path", str(GAME), "--resolution", "1280x720", str(scene)] + sys.argv[1:]
		return subprocess.run(args, cwd=ROOT, check=False, timeout=300).returncode
	finally:
		dest.unlink(missing_ok=True)
		scene.unlink(missing_ok=True)
		Path(str(dest) + ".uid").unlink(missing_ok=True)


if __name__ == "__main__":
	sys.exit(main())
