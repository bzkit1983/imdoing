---
name: imdoing-glb-bake
description: >-
  用本機 Blender 與 tools/glbkit 把已收件的 imdoing 角色 GLB 烘焙成遊戲精靈
  （13 動作 × 16 向，disp 0.542），並檢查裁切、肢體分離與面向。當要焙烘／重烘 GLB、
  修 yaw-sign 或左右方向、出檢查圖或把預覽精靈寫進 repo 時使用。不上網、不用第三方工具。
---

# 步驟 3：本機烘焙與品管

依賴：Python 3、Pillow、本機 Blender 5.2 LTS（此 box 預設 `BLENDER=/tmp/blender`，EEVEE 無介面）。在其他機器上先確認 `BLENDER` 環境變數與工作副本路徑，不要照抄。指令在 worktree 的 repo 根目錄執行。

## 合約（與 `tools/voxel_rig_bake.py` 相同，不要改）

| 項目 | 值 |
|---|---|
| 面向 | 16；k=0 正面／南，k=4 東（`Vector2.RIGHT`），k=8 背面，k=12 西 |
| 側向修正 | `SIDE_CARDINAL_BIAS` 20°（k=4 減、k=12 加） |
| 畫布 | `CANVAS_R` 96，`CANVAS_TOP` 185（高 281） |
| 縮放 | `disp` 0.542 |
| 相機 | 正交，視線 `(0, -1, -1)` |
| 超採樣 | `--ss 3`（預設） |
| 風格 | 預設 `soft`；可選 `ao`、`flat` |

身高：`--height` 預設 117（阿蘭約 63.4 px）。新主角預覽對齊 `player_remake` 時用 `--height 128`（約 69.4 px）。頭髮體積可有輕微 XZ 收縮（`HAIR_XZ_SCALE` 現為 0.88，高度不變）；不要靠改合約去「變瘦」。

## 烘焙指令

```bash
# BLENDER=/tmp/blender 是此 box 預設；其他機器請改成該機的路徑
# 阿蘭分件預覽（預設 height 117、yaw_sign -1、style soft）
BLENDER=/tmp/blender python3 tools/glbkit/bake.py \
  --glb godot/game/art/src/glb/alan_glb.glb \
  --id alan_glb --style soft

# 新主角蒙皮預覽（對齊 player_remake 身高；yaw_sign 由 YAW_SIGN_BY_ID 自動 +1）
BLENDER=/tmp/blender python3 tools/glbkit/bake.py \
  --glb godot/game/art/src/glb/player_glb.glb \
  --id player_glb --style soft --height 128
```

可選：`--only walk,idle`、`--facings 0,4,8,12`、`--yaw-sign +1` 或 `-1`、`--raw-out`、`--finalize-only`（跳過 Blender，只把已有 raw 幀裁切寫入精靈）。

輸出：`godot/game/art/sprites/<id>_*.png`，更新 `anchors.json` 與 `anim_manifest.json`，並寫 `.import` sidecar。raw 幀預設在 `/tmp/glbkit-<id>-<style>/`。

## 面向（yaw-sign）

烘焙時的 Z 軸轉向是 `yaw_sign * facing_yaw(k)`，是旋轉不是左右鏡像，掃描器、胸章、球棒的左右配置應保持不變。

| id | yaw_sign | k=4（往畫面右走） |
|---|---|---|
| 預設（含 `alan_glb`、體素角色） | `-1`（`DEFAULT_YAW_SIGN`） | 前 3/4，臉朝畫面左 |
| `player_glb` | `+1`（`YAW_SIGN_BY_ID`） | 臉朝移動方向（畫面右） |

判斷步驟（#213 的做法）：

1. 先確認共享程式有沒有被改過。若只有某個 GLB 預覽看起來反了，不要改所有角色的慣例。
2. 並排 k=4 與 k=12 的走路／待機，對照現役體素版；看臉朝哪、道具在左還是右。
3. 若只是前 3/4 讓「臉朝哪」更明顯，先問他要修哪個 id。他說只修某一預覽時，只改該 id 的 `YAW_SIGN_BY_ID`（或 `--yaw-sign`），只重烘該 id。
4. 不要用水平鏡像當修正，否則左右道具會反。

k=0 正面與 k=8 背面在改符號後應大致不變。改完再出 before／after 對照圖。

## 品管（宣稱完成前必做）

```bash
python3 tools/glbkit/check_frames.py --raw /tmp/glbkit-<id>-soft --id <id> --ss 3
```

裁切 `clip_frames` 與分離 `detach_frames` 都必須是 0；缺幀也必須是 0。只檢查已裁切精靈而不帶 `--raw` 時，裁切檢查會被跳過，所以要以 raw 為準。

還要自己看：

- 13 個動作在 k=0、4、8、12 的剪影與持物。
- 站高是否對齊對照角色。
- 現役 `player`、`player_remake` 與其他角色的精靈位元組未被改動。
- 與設計圖不符之處（髮型、光影、道具數量、動作幅度）寫進報告，不要藏。

## 接到遊戲（預覽）

照 `imdoing-char-apply`，但 GLB 預覽另外遵守：

1. 來源放 `godot/game/art/src/glb/<id>.glb`，並更新該目錄 `README.md`。
2. `skin_catalog.gd` 的 `ENTRIES` 加新 id（例如 `player_glb`，`name_key` 為 `skin.player_glb`）。
3. `godot/game/locale/strings.csv` 加四語名稱（例如「新主角（GLB 預覽）」）。
4. `tools/test_character_anims.py` 的 `REQUIRED["<id>"] = _PLAYER_ANIMS`。
5. 跑 `python3 tools/run_ci_static.py`；需要時再跑 Godot headless（CI 的 G1 是 tools static，Q1 是 godot headless）。
6. **不要**把預覽設成現役 `player`／`player_remake` 或取代對應 NPC。等他明確同意再換。

## 交付

與套用放同一個 PR，標「請勿合併，待審」。描述寫：來源 GLB、路徑（蒙皮或分件）、站高、yaw_sign、用了哪些內建動畫、自寫了哪些、`check_frames` 數字、沒動哪些現役模型、已知限制、檢查圖。Git 規則見 `imdoing-char-git`。
