#!/usr/bin/env python3
"""Static contract: docs/CODE_MAP.md matches what tools/gen_code_map.py generates."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.exit(subprocess.run([sys.executable, str(ROOT / "tools" / "gen_code_map.py"), "--check"], cwd=ROOT).returncode)
