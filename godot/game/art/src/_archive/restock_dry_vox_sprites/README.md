舊版 `restock_dry_0..3.png`（VOX 烘焙，包絡 256×96×144）。現役精靈已改為 GLB 平滑烘焙。
還原：把這四張 PNG 複製回 `godot/game/art/sprites/`，並把 `anchors.json` 的 `restock_dry_*` 改回 ax/ay/fw/fh 舊值（見 git 歷史），從 `tools/voxel_sprites.py` 的 `SKIP_VOX_REBAKE` 拿掉 `"restock_dry"`。`restock_dry.vox` 未動。
