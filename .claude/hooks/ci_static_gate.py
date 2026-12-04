#!/usr/bin/env python3
"""Claude Code adapter for the CI static gate (same rule as .cursor/hooks/ci_static_gate.py).

PostToolUse (Edit/Write/...) — mark session dirty when a gate-relevant file changes
PostToolUse (Bash)           — clear when run_ci_static prints "OK ci static"
Stop                         — block once and ask to run CI if still dirty

The relevance rule is imported from the Cursor hook so both tools stay in sync.
State lives under $TMPDIR/imdoing-ci-gate/claude-<session_id>/ (not in the repo).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "cursor_ci_gate", ROOT / ".cursor" / "hooks" / "ci_static_gate.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)  # type: ignore[union-attr]
is_ci_relevant = _mod._is_ci_relevant
OK_MARK = _mod.OK_MARK


def _state_dir(session_id: str) -> Path:
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in (session_id or "unknown"))
    d = Path(tempfile.gettempdir()) / "imdoing-ci-gate" / ("claude-" + safe)
    d.mkdir(parents=True, exist_ok=True)
    return d


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    event = str(payload.get("hook_event_name") or "")
    state = _state_dir(str(payload.get("session_id") or "unknown"))
    touched, ci_ok = state / "touched", state / "ci_ok"

    if event == "PostToolUse":
        tool = str(payload.get("tool_name") or "")
        tin = payload.get("tool_input") or {}
        if tool == "Bash":
            cmd = str(tin.get("command") or "")
            resp = payload.get("tool_response")
            out = json.dumps(resp, ensure_ascii=False) if not isinstance(resp, str) else resp
            if "run_ci_static" in cmd and OK_MARK in out:
                ci_ok.write_text("1", encoding="utf-8")
                touched.unlink(missing_ok=True)
        else:
            path = str(tin.get("file_path") or tin.get("notebook_path") or "")
            if path and is_ci_relevant(path):
                touched.write_text("1", encoding="utf-8")
                ci_ok.unlink(missing_ok=True)
        return 0

    if event == "Stop":
        if payload.get("stop_hook_active"):
            return 0
        if touched.exists() and not ci_ok.exists():
            sys.stdout.write(json.dumps({
                "decision": "block",
                "reason": (
                    "CI-relevant files were edited this session but "
                    "`python3 tools/run_ci_static.py` did not report OK. "
                    "Run it now, fix any FAIL, then finish. "
                    "Do not suggest push until it passes."
                ),
            }))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
