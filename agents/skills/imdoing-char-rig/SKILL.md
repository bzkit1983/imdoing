---
name: imdoing-char-rig
description: >-
  為已收貨的 imdoing 角色 VOX 定義分件 rig（godot/game/art/src/rig/<id>.rig.json）：
  腳中心、髖、腿分線、A-pose 手臂斜切、肩髖樞紐、尾巴／角／道具的 part／body／props box。
  當模型要進 tools/voxel_rig_bake.py 烘焙前使用；烘焙出現肢體被切錯（袖子留原地、尾巴被腿帶走、
  道具被拆開）時也回到這份。
---

# 步驟 4：定義 rig

## 輸入／產出

- 輸入：已收貨的 `.vox`。精英放 `godot/game/art/src/rig/<id>.vox`；例外：學生重做留在 `art/src/player_alt3_remake.vox`，rig 的 `source` 寫 `../player_alt3_remake.vox`（不複製模型）。
- 產出：`godot/game/art/src/rig/<id>.rig.json`。
- 輔助工具在 `tools/bake/`：`gen_rigs.py`（由幾個手選數字算出 rig）、`rig_overrides.json`（逐角色覆寫）、`preview.py`／`parts_all.sh`（分件色塊圖）。烘焙程式是 `tools/voxel_rig_bake.py`。這些輔助腳本尚未從 repo 這個位置完整試跑；第一次實際跑會用下一個新角色來驗證。

## 座標約定（最容易錯）

- voxkit 模型臉朝 **−Y**，遊戲要 **+Y** → rig 設 `"mirror_y": true`，rig 內所有座標以**翻轉後**為準。
- 彌生 `player_yayoi.vox` 已經翻好，沒有 `mirror_y`。新角色若用 voxkit 做，一律 `mirror_y: true`。
- z 向上、腳底 z=0；x 是左右。`gen_rigs.py` 的 x／z 是來源座標，y 在翻轉後才計算。

## rig.json 欄位（以 `player_yayoi.rig.json` 為範本）

| 欄位 | 意義 |
|---|---|
| `id`、`source`、`type: chibi_biped`、`note` | note 寫尺寸、來源、特殊處理原因 |
| `display_scale` | **固定 0.542**（全部共用，保留相對身高；不要逐一拉同高） |
| `supersample: 3`、`lighting: "ao"`、`outline: false` | 照彌生 |
| `feet_center` | 腳底 z<4 體素的 x、y 平均（取 0.5） |
| `hip_z`、`leg_split_x` | 腿從哪裡切、左右腿分線 |
| `arm_cut_x`、`arm_z` | 手臂切線和高度範圍 |
| `arm_cut_profile` | `[[z, 左切x, 右切x], ...]` 沿 A-pose 斜切，讓袖子跟著手臂動（Alan 的白短袖就是靠這個） |
| `shoulder_l/r`、`hip_l/r`、`waist` | 樞紐 `[x, y, z]` |
| `props_boxes` | 道具盒 `[x0,x1,y0,y1,z0,z1]`；`props_hidden_in` 列出要藏道具的動作（彌生 `walk_carry`） |
| `body_boxes` | 強制留在身體的盒子（Griffin 尾巴，避免被腿切走） |
| `part_boxes` | `[part, x0,x1,y0,y1,z0,z1, min_lum?]` 指定歸哪個部件（body／arm_l／arm_r／leg_l／leg_r／props）；第 8 個值是可選亮度下限，只搬比它亮的體素（Ran 急救箱 → `arm_r`，`min_lum` 70） |
| `props_exclude_blue` | 預設 true（彌生的藍袍／褲不會被 `props_boxes` 吃掉）；`gen_rigs.py` 產生的精英 rig 都設 false |

## 步驟

1. 在 `gen_rigs.py` 的 `M` 加一行：`'<id>': ('<id>.vox', split_x, hip_z, cut_l, cut_r, arm_z0, arm_z1, {})`。
   數字從 FRONT 渲染讀：腿分線在兩腿中間、`hip_z` 在褲／裙開叉處、手臂切線在手臂和身體之間的空隙、`arm_z` 從手到肩。
2. 特殊角色在 `rig_overrides.json` 加覆寫：`arm_w`（手臂寬）、`arm_cut_x`、`arm_z`、`body_boxes`、`part_boxes`、`note`、必要時直接給 `arm_cut_profile`。
3. 產生 rig（在這次 worktree 的 repo 根目錄執行，會印出站高 px）：
   ```bash
   python3 tools/bake/gen_rigs.py <id> --out out/bake
   # 一次產生表格裡所有角色：
   python3 tools/bake/gen_rigs.py --all --out out/bake
   # 確認無誤後才寫回正式 rig 目錄：
   python3 tools/bake/gen_rigs.py <id> --write-in-place
   ```
   必須指定角色 id，或加 `--all`。預設寫到 `--out` 或 `$BAKE_OUT`（都沒設則為 `out/bake`），不會覆寫 `godot/game/art/src/rig/`；要寫回正式目錄必須加 `--write-in-place`。來源 `.vox` 仍從 `--rig-dir`／`$RIG_DIR`（預設 `godot/game/art/src/rig`）讀取。覆寫讀 `tools/bake/rig_overrides.json`。
4. 看分件圖：
   ```bash
   python3 tools/voxel_rig_bake.py <id> --parts /tmp/<id>_parts.png
   # 或
   BAKE_OUT=/tmp bash tools/bake/parts_all.sh <id>
   ```
   每個部件不同顏色。

## 分件檢查清單

- [ ] 兩隻手臂各自完整，**袖子和手都在手臂件**，身上沒有殘留袖片（Sumi 闊袖貼身那條白邊是已知限制，要回報）。
- [ ] 腿件只有腿和鞋；長大衣／裙擺會跟腿分開擺（Ran），要在交付時說明。
- [ ] 尾巴在身體件（`body_boxes`），不在腿件。
- [ ] 角、耳朵、髮髻在 `arm_z` 之上，留在頭／身體件。
- [ ] 手上道具（急救箱、算盤、打價槍、刀）跟著正確的手（`part_boxes`），沒有被拆成幾塊。
- [ ] 肩、髖樞紐在關節位置，不在體外。
- [ ] 朝向：翻轉後臉朝 +Y，螢幕正面和設計圖 FRONT 一致（#184 修過「模型朝向反了」）。

## 畫布

`voxel_rig_bake.py` 的 `CANVAS_R = 96`、`CANVAS_TOP = 185`（原本 72／165 會裁到 Kiko、Ran 的 down 動作）。
比 Ran（126 高）更高或更寬的角色要先估：站高＋髮髻／角／帽在斜俯視下的高度不可超過 185 texel，跌倒伸出不可超過 96。
需要加大時，確認沒裁到的幀輸出完全相同（比對彌生、Kiko、Alan）。

## 完成

rig.json 和 `rig_overrides.json`／`gen_rigs.py` 的改動一起帶進烘焙 PR。接 `imdoing-char-bake`。
