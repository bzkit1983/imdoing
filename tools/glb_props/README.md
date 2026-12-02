# GLB 靜態道具烘焙（收銀機）

本機 Blender 5.2.5 + numpy + PIL，不上網、不用第三方工具。流程與空貨架相同（s=2 方塊化、`s2b` 強調外觀：±14% 色差＋深色接縫）。

```
/tmp/blender -b -P tools/glb_props/cashier_bake.py -- godot/game/art/src/glb/cashier_glb.glb /tmp/cashier_out all
python3 tools/glb_props/cashier_post.py /tmp/cashier_out register_glb      # -> register_glb_{0..3}.png + anchors json
python3 tools/glb_props/cashier_check.py godot/game/art/sprites /tmp/cashier_out /tmp/check.png
```

- `voxelize_prop.py`：貨架原型腳本，這裡只重用 `voxel_mesh / make_materials / setup / render`。
- 尺寸：128 voxel＝64 px＝1 格；收銀機 2×1 格＝256×128 voxel；x,y 等比放大到 256 寬，z 壓扁到 140 voxel（Rodin 原比例太高，見 `INTAKE_cashier.md`）。
- 前方＝GLB 的 −Y；k=0 前面朝鏡頭、1 東、2 北（見背面）、3 西。畫布規則同舊 `register_*`：寬＝佔地寬 px，高＝(佔地深＋模型高)/2，錨點＝佔地中心。
- `_post` 的 `GX,GY=340,624` 是渲染中地面中心；`FOOT`、`HZ` 要與 bake 一致。
