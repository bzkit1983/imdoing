# 分件 rig 來源模型

此資料夾放全解析角色 VOX（1 voxel = 1px），供日後 `tools/voxel_rig_bake.py` 使用。
`tools/voxel_sprites.py` 只掃描 `art/src/*.vox`，不會把這裡的模型當普通素材重烘。

目前僅有來源模型，尚無切件 `.rig.json`，也尚未登記到 `catalog.json` 或烘焙進遊戲。

| 檔案 | 角色（`elite_clerk` id） | 尺寸 | 體素 | 正面色差 |
|---|---|---|---|---|
| `alan.vox` | Alan | 60×48×117 | 99,806 | 8.5 |
| `sumi.vox` | Sumi | 66×60×111 | 94,733 | 7.9 |
| `griffin.vox` | Griffin | 72×63×105 | 96,153 | 8.9 |
| `nul.vox` | NUL | 60×36×90 | 83,645 | 6.8 |
| `ran.vox` | Ran | 66×57×126 | 171,643 | 8.3 |
| `mirror_you.vox` | Mirror You | 60×48×108 | 77,794 | 8.6 |
| `kiko.vox` | Kiko | 66×60×114 | 97,518 | 8.7 |

設計圖對照見 [`docs/concepts/elite-apose/`](../../../../../docs/concepts/elite-apose/)。

彌生 `player_yayoi` 的來源與分件 rig 烘焙見 [PR #181](https://github.com/bzkit1983/imdoing/pull/181)，不在本目錄的這次提交內。
