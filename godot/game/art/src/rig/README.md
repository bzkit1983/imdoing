# 分件 rig 來源模型

此資料夾放全解析角色 VOX（1 voxel = 1px），供 `tools/voxel_rig_bake.py` 使用。
`tools/voxel_sprites.py` 只掃描 `art/src/*.vox`，不會把這裡的模型當普通素材重烘。

彌生 `player_yayoi`（含 `.rig.json`）已由 [PR #181](https://github.com/bzkit1983/imdoing/pull/181) 合併進 main。其餘七位精英員工目前僅有來源模型，尚無切件設定，也尚未烘焙進遊戲。

| 檔案 | 角色（`elite_clerk` id） | 尺寸 | 體素 | 正面色差 | 備註 |
|---|---|---|---|---|---|
| `alan.vox` | Alan | 60×48×117 | 99,806 | 8.5 | |
| `sumi.vox` | Sumi | 66×60×111 | 94,733 | 7.9 | |
| `griffin.vox` | Griffin | 72×63×105 | 96,397 | 8.9 | 尾巴依背面／側面／俯視；側面依設計圖補上頰後膚色耳朵 |
| `nul.vox` | NUL | 60×36×90 | 83,645 | 6.8 | 側面腳與小腿置於軀幹中線下（不偏向前） |
| `ran.vox` | Ran | 66×57×126 | 171,643 | 8.3 | |
| `mirror_you.vox` | Mirror You | 60×48×108 | 77,794 | 8.6 | |
| `kiko.vox` | Kiko | 66×60×114 | 97,518 | 8.7 | |
| `player_yayoi.vox` | 彌生（player skin） | 75×60×120 | — | — | 已有 `player_yayoi.rig.json`，已烘焙 |

設計圖對照見 [`docs/concepts/elite-apose/`](../../../../../docs/concepts/elite-apose/)。
