# Agent skills (tool-agnostic)

Skills in this tree are **repo-owned procedures** for any coding agent. Discovery starts at the repo root [`AGENTS.md`](../AGENTS.md).

## Layout

```
agents/
  README.md                 ← this file
  skills/
    <skill-id>/
      SKILL.md              ← when-to-use + mandatory workflow
      references/           ← optional long-form conventions
```

## Available skills

| id | Path | Purpose |
| --- | --- | --- |
| `i18n-content` | [`skills/i18n-content/SKILL.md`](skills/i18n-content/SKILL.md) | Chinese-first design → locale CSV (`zh_TW` + `en` + `zh_CN` + `ja`) for game content |
| `playerskillvalidator` | [`skills/playerskillvalidator/SKILL.md`](skills/playerskillvalidator/SKILL.md) | Add／update／fix player skills → mandatory conflict／gap／multiplayer／input validation report |
| `tutorial-content` | [`skills/tutorial-content/SKILL.md`](skills/tutorial-content/SKILL.md) | Design／validate／ship one full tutorial Lesson (pages＋forced steps＋catalog／locale) → Validation Report |
| `pause-ui-chrome` | [`skills/pause-ui-chrome/SKILL.md`](skills/pause-ui-chrome/SKILL.md) | **全遊戲 UI chrome 母本**；paste [`imdoing-pause-ui-chrome.md`](skills/pause-ui-chrome/imdoing-pause-ui-chrome.md) |
| `game-ui-ux-architect` | [`skills/game-ui-ux-architect/SKILL.md`](skills/game-ui-ux-architect/SKILL.md) | UI／UX 4 階段；本專案風格 Skill＝`imdoing-pause-ui-chrome.md` |
| `ops-hud-chrome` | [`skills/ops-hud-chrome/SKILL.md`](skills/ops-hud-chrome/SKILL.md) | 營運 HUD；Gemini paste [`imdoing-ops-hud-chrome.md`](skills/ops-hud-chrome/imdoing-ops-hud-chrome.md) |
| `imdoing-char-pipeline` | [`skills/imdoing-char-pipeline/SKILL.md`](skills/imdoing-char-pipeline/SKILL.md) | 角色美術總流程入口：設計圖 → VOX → 驗收 → rig → 烘焙 → 套用；先讀這份 |
| `imdoing-char-sheet` | [`skills/imdoing-char-sheet/SKILL.md`](skills/imdoing-char-sheet/SKILL.md) | 角色設計圖收件／改窄 A-pose／修圖，產出 1152×864 轉面圖後直推 main |
| `imdoing-char-design-sheet` | [`skills/imdoing-char-design-sheet/SKILL.md`](skills/imdoing-char-design-sheet/SKILL.md) | 從文字為新角色生成設計圖：brief、prompt 範本、兩段式生成、修圖與交付 |
| `imdoing-char-vox` | [`skills/imdoing-char-vox/SKILL.md`](skills/imdoing-char-vox/SKILL.md) | 用 `tools/voxkit/` 把定稿設計圖建成 VOX 並自檢 |
| `imdoing-char-review` | [`skills/imdoing-char-review/SKILL.md`](skills/imdoing-char-review/SKILL.md) | 把 VOX／烘焙結果交給 Jackson 驗收；「收貨」才算過 |
| `imdoing-char-rig` | [`skills/imdoing-char-rig/SKILL.md`](skills/imdoing-char-rig/SKILL.md) | 為已收貨 VOX 定義 `rig/<id>.rig.json` 分件；輔助腳本在 `tools/bake/` |
| `imdoing-char-bake` | [`skills/imdoing-char-bake/SKILL.md`](skills/imdoing-char-bake/SKILL.md) | 用 `tools/voxel_rig_bake.py` 全解析烘焙精靈（disp 0.542）；對照腳本在 `tools/bake/` |
| `imdoing-char-apply` | [`skills/imdoing-char-apply/SKILL.md`](skills/imdoing-char-apply/SKILL.md) | 把烘焙角色接進 catalog、精英 `model_id`、Look skin；換現役模型需明確同意 |
| `imdoing-char-git` | [`skills/imdoing-char-git/SKILL.md`](skills/imdoing-char-git/SKILL.md) | 角色美術 git／PR 規則：設計圖與文件直推 main；VOX／GLB／烘焙／程式走 PR 待審 |
| `imdoing-glb-pipeline` | [`skills/imdoing-glb-pipeline/SKILL.md`](skills/imdoing-glb-pipeline/SKILL.md) | 角色 GLB → 遊戲精靈總流程入口；與 VOX 流程並列，先讀這份 |
| `imdoing-glb-intake` | [`skills/imdoing-glb-intake/SKILL.md`](skills/imdoing-glb-intake/SKILL.md) | 檢查來源 GLB 的骨架、蒙皮與內建動畫，決定蒙皮或分件路徑 |
| `imdoing-glb-anim` | [`skills/imdoing-glb-anim/SKILL.md`](skills/imdoing-glb-anim/SKILL.md) | 把內建動畫對到 13 個遊戲動作，並在同一套骨骼上補寫缺的動作 |
| `imdoing-glb-bake` | [`skills/imdoing-glb-bake/SKILL.md`](skills/imdoing-glb-bake/SKILL.md) | 用本機 Blender／`tools/glbkit` 烘焙精靈；檢查裁切、分離與面向 |

Living design specs (not skills — link, don’t duplicate):

| Spec | Path |
| --- | --- |
| UI Type Scale／Spacing | [`docs/systemdesign/uitypography.md`](../docs/systemdesign/uitypography.md) |

## Conventions

- One skill = one folder + `SKILL.md`.
- Write skills in clear imperative steps; link to living specs under `docs/` instead of copying them.
- Never put the only copy of a skill under a vendor folder (`.cursor/skills`, etc.).
