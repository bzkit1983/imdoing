<!-- Moved unchanged from AGENTS.md (relative links retargeted for this path). -->

## Skills (read when relevant)

Canonical skills live under [`agents/skills/`](../agents/skills/). Index: [`agents/README.md`](../agents/README.md).

| Skill | When to read |
| --- | --- |
| [`agents/skills/i18n-content/SKILL.md`](../agents/skills/i18n-content/SKILL.md) | Adding or editing player-visible copy: skill names/blurbs, SKU/furniture names, events, story, HUD/menu strings — even if the task is “write the design in Chinese”. |
| [`agents/skills/playerskillvalidator/SKILL.md`](../agents/skills/playerskillvalidator/SKILL.md) | Adding, updating, or fixing player skills (active／passive／ultimate), COST／loadout, skill Intent／multiplayer cast paths, or skill design conflicts — emit Validation Report before done. |
| [`agents/skills/tutorial-content/SKILL.md`](../agents/skills/tutorial-content/SKILL.md) | Designing, validating, or shipping a full tutorial Lesson (pages／forced steps／triggers／`tut.*` copy／`tutorial_catalog`) — emit Validation Report before done. |
| [`agents/skills/pause-ui-chrome/SKILL.md`](../agents/skills/pause-ui-chrome/SKILL.md) | **全遊戲 UI chrome 母本**（動森暖系 Cozy）；Gemini／Canva: [`imdoing-pause-ui-chrome.md`](../agents/skills/pause-ui-chrome/imdoing-pause-ui-chrome.md)。Pause／HUD／Prep 色票一律對齊此檔。 |
| [`agents/skills/game-ui-ux-architect/SKILL.md`](../agents/skills/game-ui-ux-architect/SKILL.md) | 遊戲 UI／UX 4 階段：資訊架構 → 線框 → 掛風格 Skill → 素材清單／生圖（唔跳步）；本專案階段 3＝`imdoing-pause-ui-chrome.md`。 |
| [`agents/skills/ops-hud-chrome/SKILL.md`](../agents/skills/ops-hud-chrome/SKILL.md) | 營運 HUD；Gemini／生圖貼 [`imdoing-ops-hud-chrome.md`](../agents/skills/ops-hud-chrome/imdoing-ops-hud-chrome.md)。 |
| [`agents/skills/imdoing-char-pipeline/SKILL.md`](../agents/skills/imdoing-char-pipeline/SKILL.md) | 角色美術總流程入口：設計圖 → VOX → 驗收 → rig → 烘焙 → 套用到遊戲；先讀這份再進各步驟 skill。 |
| [`agents/skills/imdoing-char-sheet/SKILL.md`](../agents/skills/imdoing-char-sheet/SKILL.md) | 角色設計圖收件／改窄 A-pose／修圖，產出 1152×864 轉面圖後直推 main。 |
| [`agents/skills/imdoing-char-design-sheet/SKILL.md`](../agents/skills/imdoing-char-design-sheet/SKILL.md) | 從文字為新角色生成設計圖：brief、GenerateImage prompt 範本、兩段式生成、局部修圖與交付；規格以 `imdoing-char-sheet` 為準。 |
| [`agents/skills/imdoing-char-vox/SKILL.md`](../agents/skills/imdoing-char-vox/SKILL.md) | 用 `tools/voxkit/` 把定稿設計圖建成 VOX，並跑暴露、色差、側面與回歸檢查。 |
| [`agents/skills/imdoing-char-review/SKILL.md`](../agents/skills/imdoing-char-review/SKILL.md) | 把 VOX／烘焙結果交給 Jackson 驗收；「收貨」才算過，「不收貨」回建模修。 |
| [`agents/skills/imdoing-char-rig/SKILL.md`](../agents/skills/imdoing-char-rig/SKILL.md) | 為已收貨 VOX 定義 `rig/<id>.rig.json` 分件（手臂斜切、尾巴／道具 box）。輔助腳本在 `tools/bake/`。 |
| [`agents/skills/imdoing-char-bake/SKILL.md`](../agents/skills/imdoing-char-bake/SKILL.md) | 用 `tools/voxel_rig_bake.py` 全解析烘焙精靈（disp 0.542）；不用舊區域平移腳本。對照腳本在 `tools/bake/`。 |
| [`agents/skills/imdoing-char-apply/SKILL.md`](../agents/skills/imdoing-char-apply/SKILL.md) | 把烘焙角色接進 catalog、精英 `model_id`、Look skin；換現役模型需明確同意。 |
| [`agents/skills/imdoing-char-git/SKILL.md`](../agents/skills/imdoing-char-git/SKILL.md) | 角色美術的 git／PR 規則：設計圖與文件直推 main；VOX／GLB／烘焙／程式走 PR 待審；合併只在明確指示後。 |
| [`agents/skills/imdoing-glb-pipeline/SKILL.md`](../agents/skills/imdoing-glb-pipeline/SKILL.md) | 角色 GLB → 遊戲精靈總流程入口：收件、對應動作、本機 glbkit 烘焙、預覽進 Look；先讀這份再進各 GLB skill。 |
| [`agents/skills/imdoing-glb-intake/SKILL.md`](../agents/skills/imdoing-glb-intake/SKILL.md) | 檢查來源 GLB 的骨架、蒙皮權重與內建動畫，決定走蒙皮還是分件；宣稱已綁骨也要驗證。 |
| [`agents/skills/imdoing-glb-anim/SKILL.md`](../agents/skills/imdoing-glb-anim/SKILL.md) | 把內建動畫對到 13 個遊戲動作，並在同一套骨骼上補寫缺的動作；修手飛脫與持物。 |
| [`agents/skills/imdoing-glb-bake/SKILL.md`](../agents/skills/imdoing-glb-bake/SKILL.md) | 用本機 Blender 與 `tools/glbkit` 烘焙精靈（disp 0.542）；檢查裁切、分離與 yaw-sign 面向。 |
| UI 字級／間距 | [`docs/systemdesign/uitypography.md`](systemdesign/uitypography.md)（Type Scale＋Spacing；色票只引用 pause-ui-chrome 母本）。 |

