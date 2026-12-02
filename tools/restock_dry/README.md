# 乾貨補架 GLB 平滑烘焙（不 s2b、不走 glbkit）

本機 Blender（預設 `BLENDER=/tmp/blender`）：

```bash
BLENDER=${BLENDER:-/tmp/blender}
$BLENDER -b -P tools/restock_dry/bake_layers.py -- \
  godot/game/art/src/glb/restock_dry_empty.glb \
  godot/game/art/src/glb/carton_kraft.glb \
  /tmp/restock_dry_raw
python3 tools/restock_dry/post_layers.py /tmp/restock_dry_raw /tmp/restock_dry_out
```

空架在烘焙時隱藏奶油頂蓋網格 `Recessed square field`，並把包絡壓成 256×256×144（高約 ×0.682、深約 ×1.111）。紙箱等比縮到 64 voxel，12 槽 x=±70／0、y=±70。
