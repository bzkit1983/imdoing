# 外觀調整

- 此檔是角色外觀（造型＋色調）的單一真相來源
- 工程活線：`godot/game`。存檔見 `savesystem.md`；準備選單入口見 `storepreparationphase.md`；coop 訪客見 `multiplayer.md`

# 範圍（BETA）

- **入口：** 準備回合 → 角色整備 → **外觀調整**（`look` 頁）
- **可改：** 造型 ID（`skin_id`）＋色調索引（`tint` 0..3）
- **預覽：** Look 頁右欄置中 idle 精靈（預設南向 `k=0`）；焦點列即時換模，改 tint 即改 `modulate`；**右搖桿左右**（或 R／Y）逐步循環面向（`Vox.facing_count()`，通常 16 向）
- **不做（本輪）：** 分層換裝、商店購買、劇情／事件閘、營業中換裝、網路同步外觀、多動作預覽

# 造型目錄

| ID | 顯示名 key | 說明 |
| --- | --- | --- |
| `player` | `skin.player` | 標準 |
| `player_alt1` | `skin.player_alt1` | 外星人 |
| `player_alt2` | `skin.player_alt2` | 維京人 |
| `player_alt3` | `skin.player_alt3` | 學生（現役仍是舊 90×40×130 來源；**窄 A-pose 設計圖已定稿／重做 VOX 待審**；[預覽](../concepts/elite-apose/previews/15_student_front.jpg)／[轉面圖](../concepts/elite-apose/15_student_apose.jpg)／[設計圖 vs 模型](../concepts/elite-apose/15_student_comparison.png)／[側面頭部檢查](../concepts/elite-apose/15_student_side_head_check.png)／[頭後／後頸檢查](../concepts/elite-apose/15_student_back_head_check.png)／[頸後白色修正](../concepts/elite-apose/15_student_nape_check.png)）。新模型為 60×48×117，檔案 `godot/game/art/src/player_alt3_remake.vox`，已用新 id `player_alt3_remake` rig 烘焙（`disp` 0.542，約 63px），並已列入 Look 可另選；尚未替換現役 `player_alt3.vox`／`player_alt3` 精靈（需 Jackson 同意）。 |
| `player_yayoi` | `skin.player_yayoi` | 彌生（全解析 1 voxel＝1px 分件 rig 烘焙；遊戲內 `disp` 0.542，與學生同高約 65px；無描線、AO 柔光） |
| `alan` | `skin.alan` | 精英·阿蘭（測試版 Look 可選；精靈 id＝精英 id） |
| `alan_glb` | `skin.alan_glb` | 阿蘭（GLB 預覽）：#210 試驗。自建 GLB 以本機 Blender 無介面烘焙（13 動作 × 16 向，風格 soft，`disp` 0.542；Phase 1 加肘／膝關節並重調全部動作）。現役 `alan` 與精英 `model_id` 不變，只在 Look 可另選。不升 `SAVE_VERSION`。 |
| `sumi` | `skin.sumi` | 精英·墨（測試版 Look 可選） |
| `griffin` | `skin.griffin` | 精英·格里芬（測試版 Look 可選） |
| `nul` | `skin.nul` | 精英·NUL（測試版 Look 可選） |
| `ran` | `skin.ran` | 精英·嵐（測試版 Look 可選） |
| `mirror_you` | `skin.mirror_you` | 精英·你？（測試版 Look 可選） |
| `kiko` | `skin.kiko` | 精英·紀子（測試版 Look 可選） |
| `player_alt3_remake` | `skin.player_alt3_remake` | 學生（重做）：已 bake 並已出貨、Look 可選（Jackson 2026-12-01 決定保留在選單）。`catalog.json` 的 `character_standard_id` **仍是現役** `player_alt3`，尚未替換舊模型。 |
| `thief_remake` | `skin.thief_remake` | 小偷（重做）：#201 已 bake（含側臉貼花），完整玩家動作；現役 `thief` 不變 |
| `thief_sengoku_remake` | `skin.thief_sengoku_remake` | 安桃山小偷（重做）：#201 已 bake（含側臉貼花），完整玩家動作；現役 `thief_sengoku` 不變 |
| `clerk_cashier` | `skin.clerk_cashier` | 收銀店員（現役崗位模型；完整玩家動作） |
| `clerk_restock` | `skin.clerk_restock` | 補貨店員（現役崗位模型；完整玩家動作） |
| `clerk_security` | `skin.clerk_security` | 保安員（現役崗位模型；完整玩家動作） |
| `clerk_cleaner` | `skin.clerk_cleaner` | 清潔工（現役崗位模型；完整玩家動作） |
| `player_remake` | `skin.player_remake` | 新主角（預覽）：已 bake（無側臉貼花），完整玩家動作；現役 `player` 不變 |
| `player_glb` | `skin.player_glb` | 新主角（GLB 預覽）：以 Jackson 提供、已綁骨架的 GLB 用本機 Blender 無介面烘焙（13 動作 × 16 向，風格 soft，`disp` 0.542，站高約 69.4 px，對齊 `player_remake`）。此造型單獨使用 `yaw_sign=+1`、面向移動方向；其他角色維持預設 −1。現役 `player` 與 `player_remake` 不變，只在 Look 可另選。不升 `SAVE_VERSION`。 |
| `customer_remake` | `skin.customer_remake` | 普通客人（重做）：已 bake（無側臉貼花），完整玩家動作；Look 可選。現役普通客人 NPC 預設改用此模型（`USE_CUSTOMER_REMAKE`；舊 `customer` 精靈仍保留） |
| `customer_sengoku_samurai_remake` | `skin.customer_sengoku_samurai_remake` | 安桃山武士（重做）：已 bake（無側臉貼花），完整玩家動作；Look 可選。現役安桃山武士 NPC 預設改用此模型（`USE_CUSTOMER_REMAKE`；舊精靈仍保留） |
| `customer_sengoku_civilian_remake` | `skin.customer_sengoku_civilian_remake` | 安桃山平民（重做）：已 bake（無側臉貼花），完整玩家動作；Look 可選。現役安桃山平民 NPC 預設改用此模型（`USE_CUSTOMER_REMAKE`；舊精靈仍保留） |
| `customer_sengoku_merchant_remake` | `skin.customer_sengoku_merchant_remake` | 安桃山商人（重做）：已 bake（無側臉貼花），完整玩家動作；Look 可選。現役安桃山商人 NPC 預設改用此模型（`USE_CUSTOMER_REMAKE`；舊精靈仍保留） |

**客人／場所（非 Look 頁；主題進行中覆寫）：** 現役安桃山客人預設為 `customer_sengoku_samurai_remake`／`customer_sengoku_civilian_remake`／`customer_sengoku_merchant_remake`（`place_shell.gd` 的 `USE_CUSTOMER_REMAKE`；舊 id 仍在磁碟，開關改 `false` 即還原）；`thief_sengoku`；`floor_tile_sengoku`／`wall_sengoku` — 見 [`story/themes/theme-historic.md`](story/themes/theme-historic.md)。急／慢只改行速（重做開啟時不再換 `customer_hurry`／`customer_slow` 舊模型）。

**小偷：** 現役場景仍用舊 `thief`／`thief_sengoku`（#202 測試開關可改用重做版）。重做模型 `thief_remake`／`thief_sengoku_remake` 已 bake，並已列入 Look 目錄，主角可選。設計圖：[小偷預覽](../concepts/elite-apose/previews/16_thief_front.jpg)／[轉面圖](../concepts/elite-apose/16_thief_apose.jpg)；[戰國小偷預覽](../concepts/elite-apose/previews/17_thief_sengoku_front.jpg)／[轉面圖](../concepts/elite-apose/17_thief_sengoku_apose.jpg)。

**麻煩客人：不另建模型**（Jackson 決定，2026-11-29）。麻煩客人是該主題一般客人的變體：測試版沿用該主題的現役客人模型（現代預設 `customer_remake`；安桃山三款重做）**另變色**顯示；Beta／正式版再為每個主題另行詳細設計。見 [`elitecustomer.md`](elitecustomer.md) §造型。

- 目錄模組：`godot/game/scripts/session/skin_catalog.gd`（Look 頁只讀 `ENTRIES`；新增可選造型＝在 `ENTRIES` 加一行 `{"id", "name_key", "fallback"}`，並在 `strings.csv` 加 `skin.<id>`。模型 bake 出 idle 之前不要放進 `ENTRIES`，改寫在同檔的 `PENDING_ENTRIES`。）
- **新主角預覽 `player_remake`** 已烘焙（PR #199：13 動作 × 16 向；後來審核後已拿掉側臉貼花，只用體素本體面容），列入 Look 可選；現役 `player` 不變。
- **新主角 GLB 預覽 `player_glb`** 已烘焙（Jackson 提供的已綁骨架 GLB，本機 Blender 無介面，13 動作 × 16 向，風格 soft，站高對齊 `player_remake` 約 69.4 px），列入 Look 可選；現役 `player` 與 `player_remake` 不變。不升 `SAVE_VERSION`。
- **阿蘭 GLB 預覽 `alan_glb`** 已烘焙（#210：本機 Blender 無介面，13 動作 × 16 向，風格 soft；Phase 1 加肘／膝並重調動作，補貨／搬運／交付手部改為胸前持物），列入 Look 可選；現役 `alan` 不變，精英店員 `model_id` 仍是 `alan`。不升 `SAVE_VERSION`。
- **四個客人重做** `customer_remake`／`customer_sengoku_samurai_remake`／`customer_sengoku_civilian_remake`／`customer_sengoku_merchant_remake` 已烘焙（13 動作 × 16 向；審核後已拿掉側臉貼花，只用體素本體面容），列入 Look 可選；現役客人 NPC 預設改用這四個重做模型（`place_shell.gd` 的 `USE_CUSTOMER_REMAKE`，把開關改 `false` 即還原舊模型；舊 VOX／精靈仍保留）。
- **待 bake、暫不出現在 Look：** `player_sengoku`（安桃山主角）。`clerk_base` 已 bake，但是崗位來源／預覽，仍不列入 Look。`character_standard_id` 仍為 `player_alt3`（高解析角色標準／現役學生）；`player_alt3_remake` 是另選造型，不是新標準。
- 缺玩家專用動作時：`SkinCatalog.resolve_player_anim` 把 `run`／`dash`／`walk_carry` 退到 `walk`，其餘退到 `idle`（`Vox.play_anim` 也會退到 idle）。本批新列入的重做小偷、崗位店員、學生重做都已有完整玩家動作集，不必退讓。
- Bake：`tools/voxel_sprites.py`（`CHAR_WAY`）、`tools/voxel_character_anims.py`（`CHARS`）、`godot/game/art/catalog.json`
- 分件 rig 烘焙（`player_yayoi`、七位精英、`player_alt3_remake`、`clerk_base` 預覽、現役 `clerk_cashier`／`clerk_restock`／`clerk_security`／`clerk_cleaner`）：`tools/voxel_rig_bake.py`，來源 `godot/game/art/src/rig/{id}.vox`＋`{id}.rig.json`；manifest `sources` 標 `rig_vox`（`voxel_character_anims.py` 重跑時保留）
- **Yummy Cat Express 貨車 `yummy_truck_glb`** 精靈與來源 GLB 已進 repo（13 動作 × 16 向，`yaw_sign=+1`，`--height 78`，含貓耳約 42.3 px）。**尚未**列入 Look（`skin_catalog`／`strings.csv`／`test_character_anims` 待 Cursor 接線）。不升 `SAVE_VERSION`。
- 自建 GLB 烘焙（`alan_glb`、`player_glb` 預覽；車輛見 `yummy_truck_glb`／`tools/glbkit/truck_skinned_bake.py`）：`tools/glbkit/`（`intake.py` 收件、`bake.py` 呼叫本機 Blender 無介面 + 裁切／錨點／manifest／`.import`）。分件模型走空物件骨架；已蒙皮的 GLB（例如 `player_glb`）直接用角色自己的骨骼，適合的內建動畫會對到遊戲動作，其餘在同一套骨骼上自寫。來源在 `godot/game/art/src/glb/`；manifest `sources` 標 `glb_blender`。不上網、不呼叫第三方 API。
  - `rig.json`：`mirror_y`（voxkit 來源臉朝 −Y，烘焙時翻成遊戲的 +Y）、`arm_cut_profile`（隨 A-pose 斜切手臂）、`body_boxes`／`part_boxes`（例：Griffin 尾巴留在身體、Ran 急救箱跟右手）；`source` 可指向 `art/src` 其他檔（學生重做用 `../player_alt3_remake.vox`、一般店員基礎款用 `../clerk_base.vox`、四個現役崗位用 `../clerk_{cashier,restock,security,cleaner}.vox`，不複製）
  - 共用 `disp` 0.542：1 voxel 高 ≈ 0.542 邏輯 px，保留角色間身高差
  - `tools/voxel_sprites.py` 會跳過有 `rig/{id}.rig.json` 的 `art/src/{id}.vox`，避免覆蓋 rig 烘焙的靜態圖
- 顯示倍率：`anchors.json` 可帶 `disp`（預設 1.0）；`ax`／`ay` 以貼圖像素計，`fw`／`fh` 為邏輯 px。`Vox` 套用 `scale × disp`；`Vox.fit` 亦乘 `disp`（Look 預覽放大時用全解析細節）
- 執行期經 `Vox.animated(skin_id)`／`anim_manifest`；缺 idle／未 bake → fallback `player`


# 概念設計圖（BETA 美術提升）

完整轉面圖（FRONT／BACK／SIDE／TOP，窄 A-pose）在 [`docs/concepts/elite-apose/`](../concepts/elite-apose/README.md)。以下為正面預覽。VOX 製作規範見 [`character-vox-spec.md`](character-vox-spec.md)。

## 主角與精英員工

[![主角與精英員工正面預覽](../concepts/elite-apose/previews/preview_elites.jpg)](../concepts/elite-apose/README.md)

新主角設計圖尚未編成 Look 造型（現役 `player` 仍是標準款）。彌生可選造型 `player_yayoi` 已入目錄（全解析分件 rig 烘焙，遊戲內 `disp` 0.542）；彌生當精英店員時也用 `player_yayoi`。七位精英店員已用同一方式烘焙（精靈 id＝精英 id），**測試版已列入 Look 目錄**（`alan`／`sumi`／`griffin`／`nul`／`ran`／`mirror_you`／`kiko`），見 [`eliteclerk.md`](eliteclerk.md)。

## 一般店員、客人與安桃山外觀

[![店員、客人與主題外觀正面預覽](../concepts/elite-apose/previews/preview_npcs.jpg)](../concepts/elite-apose/README.md)

`player_sengoku` 已有 VOX（PR #199），尚未 bake，不列入 Look。普通客人 `customer_remake` 與三種安桃山客人重做（`customer_sengoku_samurai_remake`／`customer_sengoku_civilian_remake`／`customer_sengoku_merchant_remake`）已烘焙（13 動作 × 16 向；審核後已拿掉側臉貼花，只用體素本體面容），列入 Look 可選；現役客人 NPC 預設改用這四個重做模型（`USE_CUSTOMER_REMAKE`；舊模型仍保留）。新主角 `player_remake` 已在 PR #199 烘焙，列入 Look 作預覽。學生造型 `player_alt3` 的窄 A-pose 轉面圖已定稿（由 Jackson 的 T-pose 設計圖改姿勢），重做 VOX 已收貨（`godot/game/art/src/player_alt3_remake.vox`，60×48×117），並以 `player_alt3_remake` 烘焙；現役 `player_alt3` 仍是舊模型，但重做版已可在 Look 另選。一般店員基礎款 VOX 已入庫（`godot/game/art/src/clerk_base.vox`，60×48×111 格，94,749 體素，目錄 id `clerk_base`；#195 修過帽子：帽冠 z96–106 蓋住頭頂、帽口約與頭髮同寬，帽簷改成正中伸出 10 格、兩側收窄的新月形並微下傾），作為四個現役崗位的 canonical 未改色來源；`clerk_base` 本身仍是預覽／未啟用（不在 Look 目錄、不可選；catalog 匯出排除見 #189，此項仍待做）。`player_alt3_remake` 已改為出貨並可在 Look 選用，因此應隨遊戲匯出，不再當預覽排除。現役 `clerk_cashier`／`clerk_restock`／`clerk_security`／`clerk_cleaner` 已改用此體型，並依舊 v1.5 Q 模型採樣的崗位色只重上 polo 與棒球帽：收銀藍 (31, 78, 121)、補貨綠 (31, 107, 74)、保安深色制服 (36, 48, 42)／帽 (26, 18, 20)、清潔黃 (232, 195, 106)。全解析分件 rig 烘焙、共用 `disp` 0.542（含帽站高約 59.1px，正面精靈高約 66.1px，比舊現役正面約 72px 稍矮、也較瘦）。拖把、徽章、圍裙此輪不加。舊 v1.5 Q 來源備份於 `godot/game/art/src/_archive/clerk_v1.5_q/`。點選範圍、頭頂名稱與陰影錨點此輪不調（見 #188）。精英店員與彌生當店員（`player_yayoi`）不變。主題進行中的覆寫規則見 [`story/themes/theme-historic.md`](story/themes/theme-historic.md)。

# 存檔

- **店主**（`save.json`／`GameState`）：`skin_id`、`unlocked_skins`、既有 `tint`
- **訪客槽**（`guest_slots.json`／`CharacterSheet`）：同樣三欄（coop 可各自造型）
- **`unlocked_skins`：** 字串 ID 陣列。**空陣列＝目錄內全部解放**（BETA 預設）。之後事件／商店只往表裡加 ID，Look UI 契約不變
- API：`is_skin_unlocked(id)`、`unlock_skin(id)`（空表時 `unlock_skin` 為 no-op，因已全開）
- 無效／未 bake 的 `skin_id` → `SkinCatalog.normalize` → `"player"`
- 本批只擴充已有欄位 `skin_id`／`unlocked_skins` 的合法值，**不升 `SAVE_VERSION`**

# 解鎖長線（BETA 不做）

- 事件／劇情旗標／金錢購買 → `unlock_skin(id)` 或寫入 `unlocked_skins`
- 若要改為「預設只開標準」，存檔寫 `unlocked_skins: ["player"]` 即可；UI 仍讀同一目錄

# 執行期

- 開局 spawn：`demo` 用 sheet／`GameState.appearance_skin_id()`（或 seat sheet 同等 API）建 `Vox.animated`
- 多人：與既有外觀相同，開局由各 seat 的 CharacterSheet／`save.json` 帶 `skin_id`（Join 上傳 sheet、`SeatTable` 持有、影分身 payload 也帶 `skin_id`）。營業中不換造型，故不必另做即時外觀同步
- 模型 ID：狀態仍在 `player._model_id`（`appearance_skin_id()` 正規化）；**每幀播放**由 `player/player_view.gd` `update_visuals` 呼叫 `Vox.play_anim`／`Vox.apply`
- 色調：`player_view.appearance_tint()` → 與狀態色相乘後寫 `_body.modulate`（host 快取 `_shown_tint`）
- 影分身：`clone_snapshot` 帶 `skin_id`；`shadow_clone` 跟 snapshot，不寫死 `player`
- 只在準備回合寫檔；營業中不換造型
- 抽出對照：[`monolith-merge-gate.md`](../alpha/monolith-merge-gate.md)／[`runtime-perf-audit.md`](../alpha/runtime-perf-audit.md) Path remapping（#175）

# UI

- Look 頁：**列表**（已解放造型＋目前裝備標示）＋**色調循環列**＋右欄置中 **idle 預覽**
- 游標移到造型列 → 預覽切該 ID（未確認也可預覽）；確認 → 寫 `skin_id` 並存檔
- 預覽面向：右搖桿左右（或 R／Y `rotate`）逐步循環；換造型時保留目前角度；離開頁銷毀預覽並重置面向
- **單一入口：** 造型＋色調只在 Look 改；確認開店頁顯示外觀摘要（造型名＋色調），不再循環店主 tint（訪客 tint 仍可在確認頁微調以便雙人辨識）

# 非目標

分層換裝、營業中換裝、網路同步、多動作預覽、獨立外觀場景、右搖桿連續旋轉。
