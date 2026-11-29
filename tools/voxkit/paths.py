"""Repo-relative paths for voxkit.

Design sheets default to docs/concepts/elite-apose/<name>.
Override the directory with VOXKIT_SHEET_ROOT (absolute or repo-relative).
"""
from __future__ import annotations

import os
from pathlib import Path

VOXKIT_ROOT = Path(__file__).resolve().parent
TOOLS_ROOT = VOXKIT_ROOT.parent
REPO_ROOT = TOOLS_ROOT.parent
DEFAULT_SHEET_DIR = REPO_ROOT / "docs" / "concepts" / "elite-apose"


def sheet_dir() -> Path:
    env = os.environ.get("VOXKIT_SHEET_ROOT", "").strip()
    if not env:
        return DEFAULT_SHEET_DIR
    p = Path(env)
    return p if p.is_absolute() else (REPO_ROOT / p)


def sheet_path(name: str) -> str:
    return str(sheet_dir() / name)
