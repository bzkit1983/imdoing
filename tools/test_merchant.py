#!/usr/bin/env python3
"""Run the merchant trip, save, and reward checks in Godot."""
from _godot_headless import run_check

if __name__ == "__main__":
    raise SystemExit(run_check("merchant", "OK merchant trips", timeout=60))
