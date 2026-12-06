# GLB 靜態道具烘焙（收銀機）

> **D 路線 Phase 2 起（2026-12-06）停用為新傢俬的必經步驟。** 3D 畫面直接載入 GLB：新傢俬把 GLB 放進
> `godot/game/art/glb3d/`，在 `scripts/view3d/view3d_props.gd` 的 `GLB_BY_ID` 加一行即可，不用烘 4 向圖。
> 這裡的烘焙只在要維持 2D 回退畫面（`-- --view2d`）時才需要；詳見 `docs/alpha/art-route-d-3d-view.md`。

本機 Blender 5.2.5 + numpy + PIL，不上網、不用第三方工具。**家具預設路徑是直接烘 GLB（平滑、平面材質），不再方格化。**

```
/tmp/blender -b -P tools/glb_props/cashier_bake.py -- godot/game/art/src/glb/cashier_glb.glb /tmp/cashier_out
python3 tools/glb_props/cashier_post.py /tmp/cashier_out register_glb      # -> register_glb_{0..3}.png + anchors json
python3 tools/glb_props/cashier_check.py godot/game/art/sprites /tmp/cashier_out /tmp/check.png
```

- `voxelize_prop.py`：只重用相機／燈光（`setup`／`render`），與貨架同一套 45° 正交投影。不再走方格化。
- 尺寸：128 voxel＝64 px＝1 格；收銀機 2×1 格＝256×128 voxel；x,y 等比放大到 256 寬，z 壓扁到 140 voxel（×0.635；Rodin 原比例太高，見 `INTAKE_cashier.md`）。比例暫定，等正式 GLB 再調。
- 材質：保留各件底色，無金屬、無高光、粗糙度 0.85。無黑色描邊。
- 前方＝GLB 的 −Y；k=0 前面朝鏡頭、1 東、2 北（見背面）、3 西。畫布規則同舊 `register_*`：寬＝佔地寬 px，高＝(佔地深＋模型高)/2，錨點＝佔地中心。
- `_post` 的 `GX,GY=340,624` 是渲染中地面中心；`FOOT`、`HZ` 要與 bake 一致。
