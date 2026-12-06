#!/usr/bin/env python3
"""Generate docs/CODE_MAP.md: per .gd file, line count + class_name/signal/const/func with line numbers.
Usage: python3 tools/gen_code_map.py [--check]   (--check exits 1 if docs/CODE_MAP.md is stale)
The output is not tracked in git (.gitignore): generate it locally when you need it."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "CODE_MAP.md"
PAT = re.compile(r"^(?:static\s+)?(class_name|signal|const|func|class)\s+([A-Za-z_]\w*)")
SHORT = {"class_name": "cn", "signal": "sig", "const": "const", "func": "fn", "class": "cls"}


def gd_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "*.gd"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return sorted(ROOT / l for l in out.splitlines() if l and (ROOT / l).exists())


def render() -> str:
    lines = [
        "# Code Map",
        "",
        "自動產生，勿手改：`python3 tools/gen_code_map.py`（G1 會檢查是否過期）。",
        "格式：`名稱:行號`。cn=class_name、sig=signal、const、cls=內部 class、fn=函式。只列頂層宣告。",
        "",
    ]
    for f in gd_files():
        text = f.read_text(encoding="utf-8", errors="replace").splitlines()
        groups: dict[str, list[str]] = {}
        for n, l in enumerate(text, 1):
            m = PAT.match(l)
            if m:
                groups.setdefault(m.group(1), []).append(f"{m.group(2)}:{n}")
        lines.append(f"## {f.relative_to(ROOT).as_posix()} ({len(text)})")
        for k in ("class_name", "signal", "const", "class", "func"):
            if k in groups:
                lines.append(f"{SHORT[k]}: " + " ".join(groups[k]))
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    new = render()
    if "--check" in sys.argv:
        old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if old != new:
            print("docs/CODE_MAP.md is stale: run `python3 tools/gen_code_map.py` and commit it")
            return 1
        print("OK code map up to date")
        return 0
    OUT.write_text(new, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(new)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
