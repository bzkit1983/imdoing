# Agent instructions (any coding agent)

This file is the **vendor-neutral entry point** for Cursor, Claude Code, Codex, Copilot, Aider, and similar tools. Do not assume Cursor-only paths.

Full document index: [`docs/INDEX.md`](docs/INDEX.md).

## Always

- Live game project: `godot/game` (Godot 4.7). Do not add features in frozen `godot/demo_*` / `godot/alpha_v0_1`.
- Design docs under `docs/systemdesign/` stay **Chinese-first**. Do not translate design markdown into other languages.
- 新小遊戲及現有小遊戲大改版，設計與評審須對照[小遊戲設計原則](docs/systemdesign/minigame-design.md)。
- Player-facing strings belong in locale CSV tables, not as hard-coded display text in `.gd` / `.tscn`.
- Growing `demo.gd`／`player.gd`／`skill_caster.gd`／`game_state.gd`／`prep_menu.gd`／`prep_pages.gd`／`customer.gd`: follow [`docs/alpha/monolith-merge-gate.md`](docs/alpha/monolith-merge-gate.md)（世界／技能 → `host/`／`player/skill_*_caster.gd`；分店／Prep 頁 → `session/`／`prep/`）。
- After changing `godot/game/**`, `tools/test_*.py`, locale CSV, anim／props manifests, or InputMap／`project.godot`／controls: **before claiming done or suggesting push**, run `python3 tools/run_ci_static.py` and fix any FAIL (same gate as GitHub CI). Local hook bootstrap: [`docs/alpha/ci-local.md`](docs/alpha/ci-local.md).

## Index

- Skills (when to read; moved from this file, wording unchanged): [`docs/agent-skills-table.md`](docs/agent-skills-table.md). Canonical skills live under [`agents/skills/`](agents/skills/). Also [`agents/README.md`](agents/README.md).
- i18n quick pointers (moved from this file, wording unchanged): [`docs/i18n-quick-pointers.md`](docs/i18n-quick-pointers.md). Spec: [`docs/alpha/i18n.md`](docs/alpha/i18n.md).
- 找程式位置先查 `docs/CODE_MAP.md`（自動產生，**不入 git**：先跑 `python3 tools/gen_code_map.py` 在本地產生；不要提交它）；合併前跑 `tools/premerge_check.sh <分支|PR號>`；GLB 烘焙資產只在 `tools/skip_vox_rebake/` 加一個空檔 `<id>`。

## Tool adapters (optional)

If a product requires its own instruction file (`.cursor/`, `CLAUDE.md`, `.github/copilot-instructions.md`, …), that file must only **point here** — do not duplicate skill bodies, or they will drift.
