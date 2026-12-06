# 店內畫面 D 路線 — 2D 模擬＋3D 呈現

- **狀態：** **完成**（Jackson 2026-12-06：「D 路線美術達成目標」）。Phase 0–2 與之後的調整全部合併（PR 233–248），隨產品版 **v2.0.0** 發佈；3D 為預設畫面。未完成的資源項目見「後續（不阻擋）」。
- **活線：** `godot/game`
- **取代：** [輕量 E](art-perspective-lite-e.md)（保留作參考）；草稿 PR 232 貨架透視烘焙試驗只作參考
- **解除：** [`voxel-3d-play-deferred.md`](voxel-3d-play-deferred.md) 對「立體店」的延後決議（僅限本文件範圍）
- **分析頁：** <https://claude.ai/artifact/TnvvriFbJUU7WybbZexQ8p>

## 一句話

玩法、碰撞、尋路、輸入、網路同步**全部留在現有 2D**；畫面改由一個跟隨鏡頭的透視 `Camera3D` 繪製。3D 層只「讀」2D 世界，不寫回任何狀態。

## 為甚麼是 D-lite，不是完整真 3D

| | D-lite（採用） | 完整真 3D |
| --- | --- | --- |
| 模擬 | 2D 不變（`CharacterBody2D`、`Pathfinder`、`_obstacles`） | 全改 `CharacterBody3D`、NavMesh |
| 網路 | 不改協定 | 同步欄位全改 Vector3 |
| 擺放／店擴大 | 照舊用格子資料 | 照舊，但碰撞要重寫 |
| 工程量 | 一個呈現層＋美術資源 | 等於重寫大部分 `demo.gd`／`player.gd`／`customer.gd` |

店內玩法本來就是平面（沒有跳躍、樓層），2D 模擬已足夠。若日後需要真 3D 物理，D-lite 的 3D 場景可以直接沿用。

## 座標合約（新）

- 1 格 = `CELL` = 64 px = **1 m**。
- 2D 世界點 `(x, y)` → 3D 點 `(x / 64, 0, y / 64)`；3D 的 +X 向東、+Z 向南、+Y 向上。
- 傢俬朝向：`k = 0` 正面朝南（+Z），`k = 1` 東，`k = 2` 北，`k = 3` 西；對應繞 Y 軸 0°／90°／180°／−90°。
- 舊合約 `u = x, v = y − z` 只剩 2D 回退模式和 Prep 擺放頁使用。

## 鏡頭

- 透視 `Camera3D`，**固定偏航（不旋轉）**。**預設 B 組：俯角 50°、FOV 28°**（Jackson 2026-12-05 選定）；開發時 F10 可即時換組比較。
- 注視點＝現行 `Camera2D` 的畫面中心；距離由 `Camera2D.zoom` 換算。所以跟隨主角、Overview、雙人中點、技能鏡頭縮放全部自動沿用，不另寫鏡頭邏輯。
- 固定偏航是刻意的：角色 16 向烘焙圖在固定偏航下永遠正確；操作方向也不用改。

## 場景組成

| 部分 | 做法 | Phase 0 |
| --- | --- | --- |
| 地板 | 依 `grid_w × grid_h` 生成一張平面，貼現役地磚（`floor_tile_0`，Z=0 的斜投影就是俯視圖，可直接當貼圖） | ✓ |
| 牆 | 依 `FLOOR_ORIGIN／FLOOR_SIZE` 逐格生成牆段模組（北牆留門洞）。南牆**全高**，每 1 m 一段，擋到角色時該段淡出到 25%（Jackson 2026-12-05 選定） | ✓ 改用 Jackson 的牆 GLB（`art/glb3d/wall_straight.glb` 直身 2.2 m、`wall_corner.glb` 轉角；與門同比例 0.55，直身依牆長微拉；GLB 不在時退回方塊）（2026-12-06） |
| 門 | `door_glb.glb` 放在北牆門洞；左右門扇依 2D `StoreDoor.open_t` 滑開 | ✓ |
| 傢俬 | 有 GLB 的直接載入，依碰撞矩形縮放、置中、轉向；沒有 GLB 的暫用烘焙圖立牌 | ✓ |
| 角色／客人／店員 | `Sprite3D` 看板，每幀複製 2D 精靈的當前幀（沿用 16 向） | ✓ |
| 地上物（污物、紙箱、特效） | 同上，看板回退 | ✓ |
| 頭頂 UI（名字、價錢牌、進度圈、提示） | 照舊由 2D 畫；每幀用 `Camera3D.unproject_position()` 算出 3D 位置，給這些 2D 節點加一個位移（玩法自己改位置時當新基準；切回 2D 還原） | ✓ |
| 分層商品 | 讀 `art/layered_shelf/<貨架>/f0/slots.json` 的格位與貨架 sku／count，在 GLB 層板上放商品 GLB（`art/glb3d/goods/`）；層板高度寫在 `view3d_props.gd` | ✓（乾貨、冷凍、冰櫃；grain／soy_sauce 沒有商品 GLB，不顯示） |
| 燈光 | 一盞 `DirectionalLight3D`（陰影）＋環境光 | ✓ |

## 實作結構

- `scripts/view3d/view3d_mirror.gd`：呈現層主節點（`Node3D`）。由 `host/day_begin.gd` 在建好世界和鏡頭後掛上；`_world` 被清掉時自己跟著釋放。
  - 建場：地板、牆、門、燈、鏡頭。
  - 每 0.25 秒掃一次 `_world` 樹，登記新節點；每幀只更新已登記節點的位置與貼圖。
  - 被 3D 取代的 2D 畫面節點設 `visibility_layer = 0`（只是不畫；物理、`_process` 照跑）。
- `scripts/view3d/view3d_props.gd`：傢俬 `vox_id → GLB` 對照表、GLB 縮放擺放。
- 不改 `demo.gd`／`player.gd`／`customer.gd` 的玩法程式；`day_begin.gd` 只加一行掛載。

- `scripts/view3d/view3d_overlays.gd`：頭頂 UI 跟 3D 位置對齊。
- `scripts/view3d/view3d_goods.gd`：貨架商品 3D 化。

### 開關

- **Phase 2 起預設開啟 3D**（2026-12-06）。`-- --view2d` 或環境變數 `IMDOING_VIEW3D=0` 回到舊 2D 畫面；headless（CI 檢查、伺服器）預設仍是 2D，要 3D 就加 `-- --view3d` 或 `IMDOING_VIEW3D=1`。
- 3D 關閉時：開發版仍掛上 3D 層（先顯示 2D，第一次按 F9 才建 3D 場景）；正式版完全不掛。
- 開發用 F11、`（數字 1 左邊的反引號鍵；Mac 的 F11 會被系統拿去「顯示桌面」）或 Ctrl＋8 開量測面板（`view3d_perf.gd`，見下方「效能量測」）。
- 開發用 F9 或 Ctrl＋9 在 3D／2D 之間即時切換（Mac 筆電用 Ctrl＋9 最方便；按鍵用輪詢讀取，不受玩法輸入吃掉事件影響；選擇保留到下一天；不進 InputMap，不給玩家）；F10 或 Ctrl＋0 循環 4 組鏡頭預設（俯角／FOV：55／32、50／28、60／36、45／24）。
- 玩家可用**右搖桿上下**調整俯角（Jackson 2026-12-06）：上推升高視角、下推調低，限在 35°–75°，推盡時每秒 45°；暫停、Prep 頁面或技能輪開著時不調（右搖桿另有用途）。調整值跨天保留，F10 換預設時歸零。對照圖（35°／50°／75°）：`docs/concepts/route-d/camera_pitch_stick.webp`。
- 燈光調校：環境變數 `IMDOING_VIEW3D_AMB`、`IMDOING_VIEW3D_SUN` 覆寫環境光與太陽強度（預設 0.45／0.1；GL Compatibility 下太陽比數字看起來強很多，這組數值讓地板顏色接近現行 2D）。
- 截圖工具（不進 CI）：`GODOT=… xvfb-run -a python3 tools/view3d_shot.py`，用 scenario 3 開一天，存 2D／3D、跟隨／總覽、各鏡頭預設截圖到 Godot user 目錄 `view3d_shots/`。加 `-- --skin=player_glb` 可換主角外觀（看 3D 骨架角色）。

## 多人同步

完全不受影響：

- 3D 層是純呈現，不產生 Intent、不改任何同步欄位。
- 每台機器各自從本機的 2D 世界（Host 權威狀態或 Client 複本）建自己的 3D 畫面。
- 雙人同畫面時鏡頭跟現有 `coop_camera_midpoint()` 走。

## 效能（桌面）

- 目標：1080p 60 fps，渲染器沿用 GL Compatibility。
- 牆段數 ≈ 周長格數（12×12 店約 50 段），之後量大改 `MultiMeshInstance3D`。
- 看板只在節點出現／消失時建立／釋放；每幀只改 transform 與貼圖。
- 只有一盞方向光開陰影；GLB 傢俬以同一 `PackedScene` 實例化（共用網格）。
- Phase 0 驗收時量 12×12 店、20 客人、4 店員的幀時間。

### 效能量測（2026-12-06，流暢度計畫 PR 1）

F11／Ctrl＋8 面板每 0.5 秒更新，截圖即可比較改前／改後：

- 第 1 行：fps、1% low（最近 240 幀的第 99 百分位幀時間換算）、平均與最差幀時間（ms）、目前畫面。
- 第 2 行：`process`／`physics` 總耗時、物理頻率、節點數。
- 第 3 行：View3D 每段每幀平均／單次最大耗時（rescan、sprites、actors、wall、camera、overlays、door+layout）。
- 第 4 行：draw call、物件數、三角形數、視窗像素、3D 縮放、螢幕更新率與倍率、vsync。
- 第 5 行：看板／骨架角色／傢俬／頭頂 UI 代理數量。
- 面板關著時不計時。驗收目標：Jackson 的 MacBook 上 Prep 休息室、補貨、開店最忙、擺放模式四個場景平均與 1% low 都 ≥30 fps。

### 流暢度（2026-12-06，流暢度計畫 PR 2）

- **角色插值**（`view3d_smooth.gd`）：主角、客人在 60 Hz 物理格移動；鏡像在每個物理格最後（`process_physics_priority = 1000`）記下前一格／這一格位置，畫面幀用 `Engine.get_physics_interpolation_fraction()` 內插。看板、骨架 GLB、頭頂 UI 都用內插後的位置。一格移動超過 128 px 視為瞬移不內插；物理格之後才被移動的節點（tween、直接設位置）直接用原位置。只影響畫面，2D 模擬、碰撞、多人同步不變。
- **3D 鏡頭**：不再抄 Camera2D 平滑後的畫面中心（它追的是一格一格跳的物理位置，和角色互相抖）。改成以 `Camera2D.get_target_position()` 為目標，鏡頭掛在角色上時加上內插位移，再用與幀率無關的指數平滑（速度沿用 Camera2D 的 `position_smoothing_speed`）；目標一幀跳超過 640 px（換場景、切 Overview、傳送）直接到位；震動 `offset` 在平滑後加上。
- 鏡像 `process_priority = 1000`：同一幀先放角色、再放鏡頭和頭頂 UI。
- **Shader 預熱**（`view3d_warmup.gd`，2026-12-06）：3D 場景第一次建好時，把所有傢俬／牆／門／商品／紙箱 GLB、骨架角色（含 X-ray pass）、半透明南牆材質、看板與地貼各放一個縮小版在地板正下方畫 4 幀再釋放，避免 GL Compatibility 第一次畫到新材質時現場編譯卡頓。一個執行階段只做一次。

## 美術資源需求

- 傢俬：沿用 Jackson 提供的 GLB 原檔（直接執行時載入，不再需要 4 向烘焙）。原型先放進 `art/glb3d/`：收銀台、乾貨補架、乾貨貨架、冰櫃、門。其餘傢俬在 GLB 到位前用立牌回退。
- 牆：Jackson 2026-12-06 提供直身＋轉角 GLB，已接上（截圖 [`../concepts/route-d/wall_glb.webp`](../concepts/route-d/wall_glb.webp)）。地板：沒有 GLB，暫用現役地磚貼圖。
- 角色：有骨架 GLB 的用即時骨架模型（現有 `player_glb`），其餘用 16 向烘焙圖做看板，之後逐個補 GLB（Phase 2 定案）。GLB 角色烘焙原本缺的 X × 1/√2 在 3D 看板下**不需要補**（看板本來就該是不壓縮的正常視圖）。

## 分階段

1. **Phase 0（原型）**：一間店，地板＋牆模組＋門＋有 GLB 的傢俬＋看板角色，跟隨鏡頭，開關切換。驗證視覺方向、幀率、多人不受影響。
2. **Phase 1（可玩）**：頭頂 UI 對齊 ✓；分層商品 3D 化 ✓；門開關動畫 ✓；冷凍櫃／冰櫃／冷凍補架 GLB ✓（2026-12-05）。補貨架紙箱 3D 化 ✓（2026-12-06，`view3d_cartons.gd`：照 2D 分層補貨架顯示的箱數與 fill_order 放 `carton_kraft`／`carton_frozen`／`carton_ice` GLB；層板高度、欄、排是量 GLB 得出的模型單位）。剩：地板正式模組件、其餘傢俬 GLB（傳送門等，啟動時 console 會印 `no GLB for …`）。
3. **Phase 2（定案）**：預設開啟 3D；角色：**有 GLB 的用即時骨架模型，沒有的保留 16 向看板，之後逐個補 GLB**（Jackson 2026-12-06 定；`view3d_actors.gd` 的 `GLB_BY_MODEL` 加一行即換，已接 `player_glb`：片段對應沿用 `tools/glbkit/skinned.py`，臀部水平位移鎖住、面向跟 2D 的 16 向平滑轉身、搬運動作在胸前顯示紙箱；clean／checkout／cast／restock／deliver 由姿勢表生成）✓；Prep 擺放頁改 3D 預覽 ✓（操作仍用角色面向選格）；停用 2D 傢俬烘焙流程 ✓。剩：休息室道具與傳送門 GLB、地板模組、桌面機量幀率。見下方「Phase 2 結果」。

## Phase 2 結果（2026-12-06）

- **預設開 3D**：見「開關」。
- **Prep 世界 3D**：`prep_world.gd` 建好世界後也掛上 3D 層。西牆員工門留洞並放門 GLB（跟 2D 員工門一起滑開）；員工休息室有自己的地板與牆；休息室道具（電腦、扭蛋機……）還沒有 GLB，暫用同色方塊／圓柱，名稱標籤照舊。
- **擺放模式 3D 預覽**（`view3d_layout.gd`）：讀 `prep_layout_controller` 的目標格、手上傢俬、朝向、能否放，在 3D 地板畫格線、目標格與佔地框（綠＝可放、紅＝不可），手上傢俬的 GLB 半透明放在目標位置。操作沒改（仍是角色面向選格，不用滑鼠）；2D 的格線與預覽圖在 3D 時藏起。
- **骨架角色補齊動作**（`view3d_poses.gd`）：清潔、收銀、施法、補貨、送貨照 `tools/glbkit/constants.py` 的 POSES 在同一套 Mixamo 骨骼生成；搬運走路用走路片段的腳＋捧箱手臂。
- **停用 2D 傢俬烘焙流程**：新傢俬只要 GLB＋`view3d_props.gd` 一行；4 向烘焙（`tools/glb_props/` 等）只為 2D 回退保留，不再是必經步驟。
- **幀率**：F11 或 Ctrl＋8 顯示 fps／目前畫面／draw call（開發用）。雲端軟體渲染不準，要在桌面機量。
- 截圖工具：`-- --prep` 拍 Prep 世界、休息室與擺放模式。

## 之後的調整（2026-12-06）

- 貨架、補貨架只縮高度 0.75 倍（`view3d_props.gd` 的 `SHELF_HEIGHT`，不重做模型）；層板、商品高度、紙箱位置跟著降，商品寬深不變。對照圖 [`../concepts/route-d/shelf_height_075.webp`](../concepts/route-d/shelf_height_075.webp)。
- 手持貨箱不再在角色身上疊一列帶商品小圖示的箱子（`box_stack` 不畫，2D、3D 都是），只看腳下的數量條；角色本身照樣捧著貨箱：走路用 `walk_carry`，站著時 `walk_carry` 停在第 0 格（`player_view.gd`），骨架 GLB 站著用 `idle_carry`（站立片段＋捧箱手臂，`view3d_poses.gd`）。對照圖 [`../concepts/route-d/carry_no_icons.webp`](../concepts/route-d/carry_no_icons.webp)。

- 跑步時手持貨箱也用捧箱動作（`walk_carry` 加快）並顯示貨箱。
- 玩家腳下的方向箭頭不再顯示（`player.gd` 的 `bind_visuals`）。
- 腳步聲跟畫面上的走路動畫同步：3D 骨架角色在左右腳交替著地時發聲（`view3d_actors.gd` 的 `_count_steps`），其餘用 2D 走路幀的第 0 格和中間格（`player_view.gd`）。
- 牆角 GLB 與直身牆在程式裡對齊（不改 GLB）：牆角高度拉到 2.557、厚度 ×1.30、往外推 0.011 m 讓兩者牆面同一平面（`view3d_walls.gd`）。
- 角色被貨架等擋住時，被擋的部分以 40% 半透明顯示（`view3d_xray.gd`）：骨架 GLB 用 stencil（只透出被擋的部分，自己手腳互擋不會透出），看板角色用不做深度測試的半透明副本。對照圖 [`../concepts/route-d/xray_behind_shelf.webp`](../concepts/route-d/xray_behind_shelf.webp)。

- 被擋時的透視層只畫朝向鏡頭的面（`CULL_BACK`）：GLB 材質是雙面的，不剔除時背對鏡頭的角色會透出正面（PR 248）。
- 頭頂需求氣泡、圖示等離地超過 24 px 的看板不投影（`SHADOW_MAX_LIFT_PX`，PR 248）。
- 3D 呈現層移動頭頂 UI 時不碰碰撞框、鏡頭、聲源等邏輯節點（`_is_logic_node`，PR 244；之前令客人卡門外、休息室入不了）。
- 全地圖鏡頭會跟主角：縮放照舊（看到整間店），鏡頭平時停在店中央；主角走近畫面邊緣（例如準備回合的休息室）時跟著推過去，回店內再慢慢回中央。2D、3D 和營業、準備回合都一樣（`host/overview_camera.gd`）。

## 結案（2026-12-06）

Jackson 確認 D 路線美術達成目標，本文件改為**現行規格**：之後店內畫面的改動以 3D 呈現層（`scripts/view3d/`）為準，2D 畫面只作回退（`--view2d`）與 headless 檢查用。

### 後續（不阻擋，有資源再做）

- 休息室道具（電腦、扭蛋機……）與傳送門的 GLB；現在是同色方塊／圓柱或立牌。
- 地板正式模組件（現用 2D 地磚貼圖）。
- 其餘角色的骨架 GLB：在 `view3d_actors.gd` 的 `GLB_BY_MODEL` 加一行即換；沒有骨架的 GLB（如 `alan_glb`）要先綁骨。
- 在桌面機量幀率（F11／Ctrl＋8）；雲端軟體渲染的數字不代表實機。
- 已知小問題：角色被另一個角色擋住時，看板透視副本也會疊在前面那個角色上。

## Phase 0 原型結果（2026-12-05）

- 截圖：[`../concepts/route-d/compare_overview.webp`](../concepts/route-d/compare_overview.webp)（總覽）、[`compare_follow.webp`](../concepts/route-d/compare_follow.webp)（跟隨）、[`camera_presets.webp`](../concepts/route-d/camera_presets.webp)（4 組鏡頭預設）、[`south_wall_fade.webp`](../concepts/route-d/south_wall_fade.webp)（南牆淡出）。
- 已跑通：scenario 3 整間店，地板、牆模組、門、收銀台／乾貨補架／乾貨貨架（GLB）、其餘傢俬立牌、角色與客人看板、跟隨鏡頭與總覽鏡頭都正常。
- 雲端軟體渲染（llvmpipe，無 GPU）下 12–28 fps，不代表桌面實際幀率；要在 Jackson 的桌面機量。
- 已知缺口（全部列在 Phase 1）：頭頂標籤仍照 2D 位置畫（畫面中心附近對位、越往邊緣越偏）；貨架商品未顯示；門不會開；冰櫃／冷凍櫃仍是立牌。
- 關閉時（預設）行為與現行完全相同：`run_ci_static.py`、`run_godot_checks.py` 全過。

## 需要 Jackson 定的事

- ~~俯角與 FOV~~：已定 B 組（50°／28°）。
- ~~南牆處理~~：已定全高、擋到人時淡出。
- ~~Phase 2 角色~~：已定有 GLB 用骨架、沒有用看板（2026-12-06）。

## 不做

- 不旋轉鏡頭。
- 不改網路協定、不改玩法數值。
- 不做網頁版。
