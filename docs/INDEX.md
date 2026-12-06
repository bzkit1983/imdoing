# 文件索引

給 coding agent 與協作者用的總目錄。硬規則仍以根目錄 [`AGENTS.md`](../AGENTS.md) 為準。本檔只做索引，不取代各份規格。

## Agent 入口

- 硬規則與入口：[`AGENTS.md`](../AGENTS.md)
- 技能何時讀（從 AGENTS.md 原樣搬出）：[`docs/agent-skills-table.md`](agent-skills-table.md)
- 技能目錄：[`agents/README.md`](../agents/README.md)、[`agents/skills/`](../agents/skills/)
- i18n 速查（從 AGENTS.md 原樣搬出）：[`docs/i18n-quick-pointers.md`](i18n-quick-pointers.md)
- i18n 規格：[`docs/alpha/i18n.md`](alpha/i18n.md)
- 本地 CI：[`docs/alpha/ci-local.md`](alpha/ci-local.md)
- 程式地圖（每個 .gd 的行數與 func／signal／const 行號；自動產生，G1 檢查過期）：[`docs/CODE_MAP.md`](CODE_MAP.md)，重新產生 `python3 tools/gen_code_map.py`
- 合併前檢查（試合 main、列衝突、跑 G1）：`tools/premerge_check.sh <分支|PR號>`
- 不重烘 VOX 的資產：`tools/skip_vox_rebake/<id>` 空檔，一資產一檔
- 巨石合併紀律：[`docs/alpha/monolith-merge-gate.md`](alpha/monolith-merge-gate.md)

## 版本與缺口

- [`docs/versioning.md`](versioning.md)
- [`docs/systemdesign-gaps.md`](systemdesign-gaps.md)
- Beta 設計：[`docs/beta/design.md`](beta/design.md)

## 系統設計（活線規格，中文為主）

目錄：[`docs/systemdesign/`](systemdesign/)

- [外觀調整](systemdesign/appearance.md) — `docs/systemdesign/appearance.md`
- [中期美術（v1.5.0）](systemdesign/art-interim-v1.5.md) — `docs/systemdesign/art-interim-v1.5.md`
- [背景音樂（BGM）](systemdesign/bgm.md) — `docs/systemdesign/bgm.md`
- [頭目戰回合（框架）](systemdesign/bossbattle.md) — `docs/systemdesign/bossbattle.md`
- [分店系統](systemdesign/branchstore.md) — `docs/systemdesign/branchstore.md`
- [cashiersystem](systemdesign/cashiersystem.md) — `docs/systemdesign/cashiersystem.md`
- [角色 VOX 製作規範（Character VOX Spec）— 草稿 v0.1](systemdesign/character-vox-spec.md) — `docs/systemdesign/character-vox-spec.md`
- [cleaningsystem](systemdesign/cleaningsystem.md) — `docs/systemdesign/cleaningsystem.md`
- [clerksystem](systemdesign/clerksystem.md) — `docs/systemdesign/clerksystem.md`
- [control](systemdesign/control.md) — `docs/systemdesign/control.md`
- [熟食系統（`cooked`）](systemdesign/cookedfoodsystem.md) — `docs/systemdesign/cookedfoodsystem.md`
- [貨品培育收成獎勵](systemdesign/cultivation-rewards.md) — `docs/systemdesign/cultivation-rewards.md`
- [customer](systemdesign/customer.md) — `docs/systemdesign/customer.md`
- [customerdelivery](systemdesign/customerdelivery.md) — `docs/systemdesign/customerdelivery.md`
- [customizedskillset](systemdesign/customizedskillset.md) — `docs/systemdesign/customizedskillset.md`
- [You don’t know the power of the dark side](systemdesign/darkside.md) — `docs/systemdesign/darkside.md`
- [難度系統（stub）](systemdesign/difficulty.md) — `docs/systemdesign/difficulty.md`
- [ecosystem](systemdesign/ecosystem.md) — `docs/systemdesign/ecosystem.md`
- [精英店員設定](systemdesign/eliteclerk.md) — `docs/systemdesign/eliteclerk.md`
- [麻煩客人設定（EliteCustomer）](systemdesign/elitecustomer.md) — `docs/systemdesign/elitecustomer.md`
- [事件系統（占位）](systemdesign/eventsystem.md) — `docs/systemdesign/eventsystem.md`
- [幫忙取貨與 COMBO](systemdesign/fetchcombo.md) — `docs/systemdesign/fetchcombo.md`
- [小遊戲：釣魚太郎（`fishing_taro`）](systemdesign/fishingtaro.md) — `docs/systemdesign/fishingtaro.md`
- [gameconcept](systemdesign/gameconcept.md) — `docs/systemdesign/gameconcept.md`
- [營運 HUD／情境 UI 美術 brief](systemdesign/hud-art-brief.md) — `docs/systemdesign/hud-art-brief.md`
- [輸入三態與虛擬搖桿（VJ）— PM／測試說明](systemdesign/inputmodes-vj.md) — `docs/systemdesign/inputmodes-vj.md`
- [行商人](systemdesign/merchant.md) — `docs/systemdesign/merchant.md`
- [Imdoing 小遊戲設計原則](systemdesign/minigame-design.md) — `docs/systemdesign/minigame-design.md`
- [小遊戲：狙擊手（小偷）](systemdesign/thief-sniper-trial.md)
- [多人連線設計報告（本機二＋線上補滿至四人）](systemdesign/multiplayer.md) — `docs/systemdesign/multiplayer.md`
- [營運回合貨品圖像介面（設計稿）](systemdesign/ops-sku-icon-ui.md) — `docs/systemdesign/ops-sku-icon-ui.md`
- [營運道具（道具袋）](systemdesign/opsitems.md) — `docs/systemdesign/opsitems.md`
- [暫停選單與掛起／恢復](systemdesign/pausemenu.md) — `docs/systemdesign/pausemenu.md`
- [角色情境 UI（Ambient Peek＋持貨／道具／技能）](systemdesign/player-context-ui.md) — `docs/systemdesign/player-context-ui.md`
- [playeraction](systemdesign/playeraction.md) — `docs/systemdesign/playeraction.md`
- [playeractiveskills](systemdesign/playeractiveskills.md) — `docs/systemdesign/playeractiveskills.md`
- [playerexport](systemdesign/playerexport.md) — `docs/systemdesign/playerexport.md`
- [playerlevel](systemdesign/playerlevel.md) — `docs/systemdesign/playerlevel.md`
- [playermovement](systemdesign/playermovement.md) — `docs/systemdesign/playermovement.md`
- [playerpassiveskills](systemdesign/playerpassiveskills.md) — `docs/systemdesign/playerpassiveskills.md`
- [playersetup](systemdesign/playersetup.md) — `docs/systemdesign/playersetup.md`
- [playerskills](systemdesign/playerskills.md) — `docs/systemdesign/playerskills.md`
- [AGI → 移動速度](systemdesign/playerstats.md) — `docs/systemdesign/playerstats.md`
- [playerultimateskills](systemdesign/playerultimateskills.md) — `docs/systemdesign/playerultimateskills.md`
- [procurement](systemdesign/procurement.md) — `docs/systemdesign/procurement.md`
- [評價系統](systemdesign/ratingsystem.md) — `docs/systemdesign/ratingsystem.md`
- [replenishmentsystem](systemdesign/replenishmentsystem.md) — `docs/systemdesign/replenishmentsystem.md`
- [存檔](systemdesign/savesystem.md) — `docs/systemdesign/savesystem.md`
- [shadowclone](systemdesign/shadowclone.md) — `docs/systemdesign/shadowclone.md`
- [shopitem](systemdesign/shopitem.md) — `docs/systemdesign/shopitem.md`
- [過渡／Demo 等級對照（不作產品閘）](systemdesign/shopprogress.md) — `docs/systemdesign/shopprogress.md`
- [shopsetup](systemdesign/shopsetup.md) — `docs/systemdesign/shopsetup.md`
- [音效需求表（不含 BGM）](systemdesign/soundeffects.md) — `docs/systemdesign/soundeffects.md`
- [stockpricesystem](systemdesign/stockpricesystem.md) — `docs/systemdesign/stockpricesystem.md`
- [stocksystem](systemdesign/stocksystem.md) — `docs/systemdesign/stocksystem.md`
- [storeoperationphase](systemdesign/storeoperationphase.md) — `docs/systemdesign/storeoperationphase.md`
- [storepreparationphase](systemdesign/storepreparationphase.md) — `docs/systemdesign/storepreparationphase.md`
- [劇情模式框架](systemdesign/storysystem.md) — `docs/systemdesign/storysystem.md`
- [事件任務內容（Stub）](systemdesign/taskcontent-event-stub.md) — `docs/systemdesign/taskcontent-event-stub.md`
- [營運任務內容（測試）](systemdesign/taskcontent-ops-test.md) — `docs/systemdesign/taskcontent-ops-test.md`
- [劇情任務內容（Stub）](systemdesign/taskcontent-story-stub.md) — `docs/systemdesign/taskcontent-story-stub.md`
- [任務系統設定](systemdesign/tasksystem.md) — `docs/systemdesign/tasksystem.md`
- [thiefsystem](systemdesign/thiefsystem.md) — `docs/systemdesign/thiefsystem.md`
- [教學模式](systemdesign/tutorial.md) — `docs/systemdesign/tutorial.md`
- [UI 字級與間距（Design Guide）](systemdesign/uitypography.md) — `docs/systemdesign/uitypography.md`

### 劇情

- [劇情章節開檔目錄](systemdesign/story/README.md) — `docs/systemdesign/story/README.md`
- [後日談（開檔）](systemdesign/story/afterstory.md) — `docs/systemdesign/story/afterstory.md`
- [第一章（開檔）](systemdesign/story/chapter-01.md) — `docs/systemdesign/story/chapter-01.md`
- [第二章｜破局（開檔）](systemdesign/story/chapter-02.md) — `docs/systemdesign/story/chapter-02.md`
- [第3章｜進程槽（開檔）](systemdesign/story/chapter-03.md) — `docs/systemdesign/story/chapter-03.md`
- [第4章｜進程槽（開檔）](systemdesign/story/chapter-04.md) — `docs/systemdesign/story/chapter-04.md`
- [第5章｜進程槽（開檔）](systemdesign/story/chapter-05.md) — `docs/systemdesign/story/chapter-05.md`
- [第6章｜進程槽（開檔）](systemdesign/story/chapter-06.md) — `docs/systemdesign/story/chapter-06.md`
- [第7章｜進程槽（開檔）](systemdesign/story/chapter-07.md) — `docs/systemdesign/story/chapter-07.md`
- [第8章｜進程槽（開檔）](systemdesign/story/chapter-08.md) — `docs/systemdesign/story/chapter-08.md`
- [最終章（開檔）](systemdesign/story/finale.md) — `docs/systemdesign/story/finale.md`
- [角色成長分析（產品建議 · 節奏跟 story_slot）](systemdesign/story/growth-character.md) — `docs/systemdesign/story/growth-character.md`
- [貨品／資金／規模分析（產品建議 · theme × slot）](systemdesign/story/growth-economy.md) — `docs/systemdesign/story/growth-economy.md`
- [技能／奧義分析（產品建議 · 掛 theme_id）](systemdesign/story/growth-skills.md) — `docs/systemdesign/story/growth-skills.md`
- [劇情框架 × 現有設計對照與成長缺口](systemdesign/story/progression-crossref.md) — `docs/systemdesign/story/progression-crossref.md`
- [序章（開檔）](systemdesign/story/prologue.md) — `docs/systemdesign/story/prologue.md`

### 主題

- [劇情主題目錄](systemdesign/story/themes/README.md) — `docs/systemdesign/story/themes/README.md`
- [主題：破局：多元宇宙／穿越時空（開檔）](systemdesign/story/themes/theme-break.md) — `docs/systemdesign/story/themes/theme-break.md`
- [主題：極端氣候／災難營運（開檔）](systemdesign/story/themes/theme-climate.md) — `docs/systemdesign/story/themes/theme-climate.md`
- [主題：劍與魔法（開檔）](systemdesign/story/themes/theme-fantasy.md) — `docs/systemdesign/story/themes/theme-fantasy.md`
- [主題：安桃山／日本戰國（`theme_historic`）](systemdesign/story/themes/theme-historic.md) — `docs/systemdesign/story/themes/theme-historic.md`
- [主題：鏡子宇宙／規則變異（開檔）](systemdesign/story/themes/theme-mirror.md) — `docs/systemdesign/story/themes/theme-mirror.md`
- [主題：遠古儀式／禁忌貨（開檔）](systemdesign/story/themes/theme-ritual.md) — `docs/systemdesign/story/themes/theme-ritual.md`
- [主題：高密度科技（開檔）](systemdesign/story/themes/theme-tech.md) — `docs/systemdesign/story/themes/theme-tech.md`

### 頭目

- [頭目：外星大土豪（測試版）](systemdesign/bosses/alien_tycoon.md) — `docs/systemdesign/bosses/alien_tycoon.md`

## Alpha 活線規格與工程文件

仍留在 [`docs/alpha/`](alpha/)。下列不是這次封存的對象：現行技術評估 v0.4、CI／i18n／動畫／匯出等活線規格，以及性質未完全確定的審計／商務評估（例如 `runtime-perf-audit.md`、`console-business.md`、`multiplayer-local-vs-online-gap.md`）。不確定的一律保留原位。

- [角色十六向面向](alpha/animation-facing-8way.md) — `docs/alpha/animation-facing-8way.md`
- [Alpha v1.0 動作／動畫 — 待處理表](alpha/animation-pending.md) — `docs/alpha/animation-pending.md`
- [Alpha v1.0 角色動作與動畫](alpha/animation-v1.0.md) — `docs/alpha/animation-v1.0.md`
- [本地 CI 閘門（減少遠端 FAIL）](alpha/ci-local.md) — `docs/alpha/ci-local.md`
- [主機商務評估：開發者帳號／中介埠／埠接商](alpha/console-business.md) — `docs/alpha/console-business.md`
- [Alpha 版本設計](alpha/design.md) — `docs/alpha/design.md`
- [匯出預設（Web + Steam 候選桌面）](alpha/export-presets.md) — `docs/alpha/export-presets.md`
- [Noto Sans CJK 子集化方案（多語）](alpha/fonts-subset.md) — `docs/alpha/fonts-subset.md`
- [Godot 小版本 ↔ console middleware 對齊](alpha/godot-middleware-pin.md) — `docs/alpha/godot-middleware-pin.md`
- [GodotSteam 接入（M3）](alpha/godotsteam-setup.md) — `docs/alpha/godotsteam-setup.md`
- [字串表（i18n）](alpha/i18n.md) — `docs/alpha/i18n.md`
- [Alpha → v1 實作對照（設計已落地項）](alpha/implementation-status.md) — `docs/alpha/implementation-status.md`
- [巨石合併紀律（tech-review L4／T1）](alpha/monolith-merge-gate.md) — `docs/alpha/monolith-merge-gate.md`
- [本機多人 vs 網上連線：全面對照報告](alpha/multiplayer-local-vs-online-gap.md) — `docs/alpha/multiplayer-local-vs-online-gap.md`
- [多人煙霧清單（tech-review v0.2 · G2）](alpha/multiplayer-smoke-checklist.md) — `docs/alpha/multiplayer-smoke-checklist.md`
- [效能基線 J1（滿店＋技能＋雙人）](alpha/perf-baseline-j1.md) — `docs/alpha/perf-baseline-j1.md`
- [Alpha 計劃](alpha/plan.md) — `docs/alpha/plan.md`
- [Runtime performance audit — `godot/game/scripts`](alpha/runtime-perf-audit.md) — `docs/alpha/runtime-perf-audit.md`
- [Steam 產品化衝刺（H1–H3）](alpha/steam-productization.md) — `docs/alpha/steam-productization.md`
- [技術評估 v0.4（可持續／效能／遊戲設計／平台；現行）](alpha/tech-review-v0.4.md) — `docs/alpha/tech-review-v0.4.md`
- [店內畫面 D 路線 — 2D 模擬＋3D 呈現](alpha/art-route-d-3d-view.md)（完成，現行規格，v2.0.0）— `docs/alpha/art-route-d-3d-view.md`
- [店內透視感改善 — 輕量 E 路線](alpha/art-perspective-lite-e.md)（已被 D 路線取代，參考）— `docs/alpha/art-perspective-lite-e.md`
- [真 3D 遊玩相機／Skeleton3D — 延後里程碑](alpha/voxel-3d-play-deferred.md) — `docs/alpha/voxel-3d-play-deferred.md`
- [Voxel Cartoon Shading（活線＝烘焙端）](alpha/voxel-cartoon-shading.md) — `docs/alpha/voxel-cartoon-shading.md`
- [Voxel 高解析度升模計劃（畫面尺寸不變）](alpha/voxel-hires-scale-plan.md) — `docs/alpha/voxel-hires-scale-plan.md`
- [Alpha V0.1　Voxel 初模](alpha/voxel-v0.1.md) — `docs/alpha/voxel-v0.1.md`

## 歷史評審封存

已從 `docs/alpha/` 移到 [`docs/archive/alpha/`](archive/alpha/)（`git mv`）。v0.1–v0.3 為已取代的技術評估；**現行**評估仍是 [`docs/alpha/tech-review-v0.4.md`](alpha/tech-review-v0.4.md)。

- 技術評估 v0.1：[`docs/archive/alpha/tech-review-v0.1.md`](archive/alpha/tech-review-v0.1.md)
- 技術評估 v0.2：[`docs/archive/alpha/tech-review-v0.2.md`](archive/alpha/tech-review-v0.2.md)
- 技術評估 v0.3：[`docs/archive/alpha/tech-review-v0.3.md`](archive/alpha/tech-review-v0.3.md)

## 概念稿與美術簡報

- [涷櫃／雪櫃／補貨倉／貨箱（Rodin GLB → 平滑烘焙）](concepts/cold-fixtures/README.md) — `docs/concepts/cold-fixtures/README.md`
- [角色 A-pose 設計圖（Chibi + Voxel）](concepts/elite-apose/README.md) — `docs/concepts/elite-apose/README.md`
- [四個客人重做烘焙預覽](concepts/elite-apose/customers_bake/README.md) — `docs/concepts/elite-apose/customers_bake/README.md`
- [NPC／外觀設計圖說明（窄 A-pose 轉面圖，GB-18）](concepts/elite-apose/npc_design_notes.md) — `docs/concepts/elite-apose/npc_design_notes.md`
- [新主角 player_remake 烘焙檢查圖](concepts/elite-apose/player_noeye/README.md) — `docs/concepts/elite-apose/player_noeye/README.md`
- [角色設計圖生成 prompt](concepts/elite-apose/prompts/README.md) — `docs/concepts/elite-apose/prompts/README.md`
- [分層貨架（layered runtime shelf）— 實作簡報 / Implementation brief for Cursor](concepts/layered-shelf/IMPLEMENTATION_BRIEF.md) — `docs/concepts/layered-shelf/IMPLEMENTATION_BRIEF.md`
- [故事／世界／Intro／敍事 — 專業設計 Brainstorm](concepts/story-world-narrative-brainstorm.md) — `docs/concepts/story-world-narrative-brainstorm.md`
- [十章成長概念藍圖](concepts/ten-chapter-growth-blueprint.md) — `docs/concepts/ten-chapter-growth-blueprint.md`

## Demo 範圍（已凍結專案）

- [demov0_1scope](demo/demov0_1scope.md) — `docs/demo/demov0_1scope.md`
- [DEMO V0.2 Scope](demo/demov0_2scope.md) — `docs/demo/demov0_2scope.md`
- [DEMO V0.31 Scope](demo/demov0_31scope.md) — `docs/demo/demov0_31scope.md`
- [DEMO V0.3 Scope](demo/demov0_3scope.md) — `docs/demo/demov0_3scope.md`
- [DEMO V0.4 Scope](demo/demov0_4scope.md) — `docs/demo/demov0_4scope.md`
- [DEMO V0.5 Scope](demo/demov0_5scope.md) — `docs/demo/demov0_5scope.md`
- [DEMO V0.6 Scope](demo/demov0_6scope.md) — `docs/demo/demov0_6scope.md`

## 可玩建置（Web export）

- 現況：[`docs/play/`](play/)（說明見 [`docs/play/README.md`](play/README.md)）
- 歷史版本：[`docs/play-v03/`](play-v03/)、[`docs/play-v031/`](play-v031/)、[`docs/play-v04/`](play-v04/)、[`docs/play-v05/`](play-v05/)、[`docs/play-v06/`](play-v06/)、[`docs/play-alpha-v01/`](play-alpha-v01/)
- 網站入口：[`docs/index.html`](index.html)

## 工作紀錄

- [`docs/Bzho_log/`](Bzho_log/)

- [2026-12-04　營運 UI 全面 Cozy 化與圖示分類整理](Bzho_log/20261204_營運UI全面Cozy化與圖示分類整理.md) — `docs/Bzho_log/20261204_營運UI全面Cozy化與圖示分類整理.md`
- [2026-11-18　收銀取消 Circle ＋ INT／技能重做](Bzho_log/20261118_收銀取消Circle與INT技能重做.md) — `docs/Bzho_log/20261118_收銀取消Circle與INT技能重做.md`
- [Fix `bool()` crash in crowd / temp_clerk checks](Bzho_log/fix_bool_constructor_6529256b.plan.md) — `docs/Bzho_log/fix_bool_constructor_6529256b.plan.md`
- [Fix `_dash_guests` `bool()` crash](Bzho_log/fix_dash_guests_bool_21ed24b6.plan.md) — `docs/Bzho_log/fix_dash_guests_bool_21ed24b6.plan.md`
- [Fix HUD freed target + keyboard/VJ control hardening](Bzho_log/fix_hud_freed_target_fc1871c3.plan.md) — `docs/Bzho_log/fix_hud_freed_target_fc1871c3.plan.md`
- [Fix HUD `String()` crash + same-class scan](Bzho_log/fix_hud_string_ctor_e2bb12be.plan.md) — `docs/Bzho_log/fix_hud_string_ctor_e2bb12be.plan.md`
- [Input modes + LoL-style VJ](Bzho_log/input_mode_vj_f5c99c4c.plan.md) — `docs/Bzho_log/input_mode_vj_f5c99c4c.plan.md`

## 搜尋排除（二進位）

為減少搜尋雜訊，根目錄 [`.rgignore`](../.rgignore) 與 [`.cursorindexingignore`](../.cursorindexingignore) 排除 `*.png`、`*.vox`、`*.glb`、`*.import` 以及 `godot/game/art/src/_archive/`。這些檔仍在 repo，需要時可直接讀取。未改 `.gitignore`，也未改 Godot 專案檔。
