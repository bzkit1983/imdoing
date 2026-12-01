# glbkit — 自建 GLB → 遊戲精靈

本機用 Blender 無介面把角色 GLB 烘焙成與 `tools/voxel_rig_bake.py` 相同合約的精靈。不上網、不呼叫第三方 API。

## 依賴

- Python 3 + Pillow（已有）
- Blender 5.2 LTS 官方 Linux 包，設 `BLENDER`（本 box 預設 `/tmp/blender`）

## 流程

```bash
# 收件報告
python3 tools/glbkit/intake.py path/to/char.glb

# 烘焙（13 動作 × 16 向；預設風格 soft）
BLENDER=/tmp/blender python3 tools/glbkit/bake.py \
  --glb godot/game/art/src/glb/alan_glb.glb \
  --id alan_glb --style soft
```

輸出：`godot/game/art/sprites/<id>_*.png`、更新 `anchors.json` 與 `anim_manifest.json`、合成 `.import` sidecar。

風格：`soft`（柔和主光，預設；較接近現役體素精靈）、`ao`（主光 + EEVEE AO）、`flat`（較平、少陰影）。Phase 0 比較後採用 soft。相機、畫布、`disp` 0.542、16 向與體素烘焙相同。

## 授權

Blender 本身是 GPL；本工具腳本隨倉庫授權。烘焙產出的精靈／GLB 不是 GPL。來源 GLB 由 Jackson 提供，已授權可商用放入遊戲。

## Phase 1（肘／膝）

骨架在肩、肘、髖、膝處分節：上臂（短袖＋袖口）接到肩，前臂＋拇指接到肘；褲管在膝部分切並封蓋，小腿＋鞋接到膝。肘／膝彎曲用 `elb_*`／`knee_*`（肘為負值，手才會往角色面前伸出；臉朝 −Y）。`restock`／`walk_carry`／`deliver` 會顯示一個本機生成的紙箱道具。

站高與畫布合約不變（`CANVAS_R=96`、`CANVAS_TOP=185`、`disp` 0.542，站高約 63.4 px）。高舉手臂改以屈肘＋前伸來避免畫布裁切，不改合約。

檢查裁切與肢體分離：

```bash
python3 tools/glbkit/check_frames.py --raw /tmp/glbkit-alan_glb-soft --id alan_glb --ss 3
```

## 有骨架的 GLB（蒙皮）

若 GLB 含 Armature 與 `JOINTS`／`WEIGHTS`，`blender_bake.py` 會自動走蒙皮路徑：用角色自己的骨骼，採樣內建動畫（適合的會對到 13 個遊戲動作），其餘動作在同一套骨骼上自寫關鍵幀。不要拆件、也不要套用 Armature 修改器。站高可用 `--height 128` 對齊 `player_remake`（約 69.4 px）。烘焙時會丟掉未蒙皮的多餘網格（例如匯出殘留的 Icosphere），並把根位移（Hips XY）抵銷，讓精靈在原地循環。

預設 Z 軸轉向符號為 `-1`（與阿蘭／體素烘焙相同：k=4 面朝畫面左）。`player_glb` 單獨使用 `+1`（`YAW_SIGN_BY_ID` 或 `--yaw-sign +1`），讓角色面向移動方向（往畫面右走時臉朝右；k=0 正面與 k=8 背面不變）。這是繞垂直軸旋轉，不是左右鏡像，掃描器與球棒的左右配置不變。

## Agent skills

完整收件、對應動作與烘焙步驟見 [`agents/skills/imdoing-glb-pipeline/SKILL.md`](../../agents/skills/imdoing-glb-pipeline/SKILL.md)（以及 `imdoing-glb-intake`、`imdoing-glb-anim`、`imdoing-glb-bake`）。

## 車輛 GLB（`yummy_truck_glb`）

妹妹的 Yummy Cat Express 貨車用自己的 `MOTION_RIG`（frame／bed／gate／輪子／耳朵／後照鏡），不是 Mixamo，不能直接跑 `bake.py` 的蒙皮路徑。重烘：

```bash
BLENDER=/tmp/blender blender -b -P tools/glbkit/truck_skinned_bake.py -- \
  --glb godot/game/art/src/glb/yummy_truck_glb.glb \
  --out /tmp/glbkit-yummy_truck_glb-soft \
  --id yummy_truck_glb --height 78 --yaw-sign +1 --style soft

BLENDER=/tmp/blender python3 tools/glbkit/bake.py \
  --glb godot/game/art/src/glb/yummy_truck_glb.glb \
  --id yummy_truck_glb --style soft --finalize-only \
  --raw-out /tmp/glbkit-yummy_truck_glb-soft
```

此造型單獨使用 `yaw_sign=+1`（`YAW_SIGN_BY_ID`），其他角色維持預設 `-1`。
