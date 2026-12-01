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
