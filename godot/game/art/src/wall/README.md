# 現代牆來源：wall v2（加厚、平滑）

現役預設牆精靈 `art/sprites/wall_0..3.png`（id `wall`）是 `tools/wall_thick_bake.py` 烘出來的，不是從 `src/wall.vox` 烘出來。Jackson 於 2026-12-02 批核設計圖 v2（「OK可以」）。`wall_sengoku`（安桃山）沒有改。

## 規格

- 包絡 **128 × 32 × 128 voxel**（寬 × 深 × 高；0.5 px／voxel）。深度由舊的 16 voxel（8 px）加到 **32 voxel（16 px）**，讓灰頂蓋與東西側牆看得出厚度。頂蓋高 16 voxel（8 px），四周各出沿 2 voxel，仍算在 128 總高內。佔格不變：一段牆仍是 1 格長、1 格高。
- 平滑，無 s2b／小立方體、無黑邊。店內面：奶油上牆、細赤陶分線、綠色踢腳；店外面：淺灰；頂蓋與厚度：灰。
- 相機與大門相同（正交 45°、烘完 X 縮 1/√2、同一組太陽光，Blender EEVEE）。朝向 0＝店內面（北牆）、2＝店外面（南牆）、1／3＝東西側。

| 精靈 | 畫布 | 錨點 | fw×fh | 舊值 |
|---|---|---|---|---|
| `wall_0`／`wall_2`（北／南） | 64×80 | ax=32、ay=72 | 64×16 | 64×72，ay=68，fh=8 |
| `wall_1`／`wall_3`（西／東） | 16×128 | ax=8、ay=96 | 16×64 | 8×128，ax=4，fw=8 |
| `door_cap_0`／`door_cap_2` | 128×80 | ax=64、ay=72 | 128×16 | 新增 |

`door_cap_*` 是蓋在大門門楣上的 2 格灰頂蓋，讓頂蓋連續；它是獨立精靈，由 `scripts/store_door.gd` 疊在門上，原 `door_0..3` 沒有改。

## 檔案

- `interior.png`／`exterior.png`／`cap.png`／`end.png`：無縫貼圖（`tools/wall_thick_bake.py` 以固定亂數種子生成，U 方向接縫差為 0）。
- 重烘：`python3 tools/wall_thick_bake.py --out /tmp/wall_bake [--blender /tmp/blender] [--install]`。
- 契約測試：`tools/test_wall_thick_art.py`（靜態）、`tools/test_south_wall_fade.py`（Godot headless）。

## 南牆局部淡出

南牆（朝向 2）放在 `world_build.gd` 建的 `SouthWalls` 節點（y-sort，不再用 `z_index -5`），所以會擋住牆內側的人與傢俬；`scripts/south_wall_fade.gd` 讓被擋住的那一段（64 px）在約 0.15 秒內淡到 `modulate.a≈0.3`，離開後回到 1.0。碰撞（`solid()`、`t=18`）沒有動。

## 還原成舊 VOX 牆

1. 把 `src/_archive/wall_vox_sprites/wall_0..3.png` 複製回 `art/sprites/`。
2. 把 `anchors.json` 的 `wall_0..3` 改回舊值（見上表）。
3. 從 `tools/voxel_sprites.py` 的 `SKIP_VOX_REBAKE` 拿掉 `"wall"`；也可以直接對 `wall` 跑 `tools/voxel_sprites.py` 從 `src/wall.vox` 重烘。
4. 若要回到舊的牆層順序，把 `world_build.gd` 南牆那段改回 `run_wall(..., 2)`（不傳 `parent`）。
