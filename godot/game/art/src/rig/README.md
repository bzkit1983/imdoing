# 分件 rig 來源模型

此資料夾放全解析角色 VOX（1 voxel = 1px），供 `tools/voxel_rig_bake.py` 使用。
`tools/voxel_sprites.py` 只掃描 `art/src/*.vox`，不會把這裡的模型當普通素材重烘。

彌生 `player_yayoi`（含 `.rig.json`）已由 [PR #181](https://github.com/bzkit1983/imdoing/pull/181) 合併進 main。七位精英員工、學生重做預覽 `player_alt3_remake`、一般店員基礎款 `clerk_base`（canonical 來源／預覽）與現役四崗位 `clerk_cashier`／`clerk_restock`／`clerk_security`／`clerk_cleaner`（基礎款體型＋崗位改色）也已有 `{id}.rig.json` 並已烘焙（共用 `disp` 0.542，保留相對身高）。

- voxkit 來源臉朝 −Y，`rig.json` 設 `mirror_y: true`，座標以翻轉後為準。
- `player_alt3_remake.rig.json` 的 `source` 指向 `../player_alt3_remake.vox`，模型不複製到這裡。
- `clerk_base.rig.json` 的 `source` 指向 `../clerk_base.vox`，模型不複製到這裡。此檔是四個現役崗位的 canonical 未改色來源，本身不是現役崗位。
- 現役 `clerk_{cashier,restock,security,cleaner}.rig.json` 的 `source` 指向對應的 `../clerk_*.vox`（由 `clerk_base.vox` 只改 polo／帽色，幾何相同），模型不複製到這裡。舊 v1.5 Q 來源在 `art/src/_archive/clerk_v1.5_q/`。拖把／徽章／圍裙未加。
- 重烘：`python3 tools/voxel_rig_bake.py alan sumi griffin nul ran mirror_you kiko player_alt3_remake clerk_base clerk_cashier clerk_restock clerk_security clerk_cleaner --jobs 8`（需 numpy＋Pillow；同一時間只跑一個，因為會寫同一份 anchors／manifest）。

| 檔案 | 角色（`elite_clerk` id） | 尺寸 | 體素 | 正面色差 | 備註 |
|---|---|---|---|---|---|
| `alan.vox` | Alan | 60×48×117 | 99,806 | 8.5 | |
| `sumi.vox` | Sumi | 66×60×111 | 94,733 | 7.9 | |
| `griffin.vox` | Griffin | 72×63×105 | 96,397 | 8.9 | 尾巴依背面／側面／俯視；側面依設計圖補上頰後膚色耳朵 |
| `clerk_nul.vox` | NUL | 60×36×90 | 83,645 | 6.8 | 側面腳與小腿置於軀幹中線下（不偏向前） |
| `ran.vox` | Ran | 66×57×126 | 171,643 | 8.3 | |
| `mirror_you.vox` | Mirror You | 60×48×108 | 77,794 | 8.6 | |
| `kiko.vox` | Kiko | 66×60×114 | 97,518 | 8.7 | |
| `player_yayoi.vox` | 彌生（player skin） | 75×60×120 | — | — | 已有 `player_yayoi.rig.json`，已烘焙 |

烘焙後遊戲內身高（`disp` 0.542）：Alan 63px、Sumi 60px、Griffin 57px（含角）、NUL 49px、Ran 68px、Mirror You 59px、Kiko 60px、學生重做 63px、彌生 65px、一般店員（基礎款與四個現役崗位，同一體型）站高 60.2px、正面精靈高約 67.2px（舊 v1.5 Q 現役正面約 72px）。

設計圖對照見 [`docs/concepts/elite-apose/`](../../../../../docs/concepts/elite-apose/)。
