# 地磚來源：floor_cream_v3

現役預設地磚精靈 `art/sprites/floor_tile_0.png`（id `floor_tile`，只朝向 0）是 seamless 奶油乙烯磚貼圖，不是從 `src/floor_tile.vox` 烘出來的。

Jackson 於 2026-12-02 批核試做 v3（「好先用這個」）後放入遊戲。錨點不變：`ax=32`、`ay=36`、`fw=64`、`fh=64`、`hires=true`。尺寸仍是 64×68。`floor_tile_sengoku` 未改。

## 怎麼做的

1. 以 Python 生成 1024×1024 seamless 貼圖 `floor_cream_v3_tex.png`：每格 2×2 奶油磚，兩種接近的色調交錯（淺米白 `(245,236,218)` 與淺米色 `(234,220,196)`），灰縫極細極淺 `(226,214,194)`，約 1 px（遊戲 64 px 尺度），淺凹槽與柔和緞面光澤；無污漬、無 voxel／小立方體。
2. 本機 `/tmp/blender` 以法線／凹凸與柔和頂光把照明烘進平面精靈（僅方向光，保證無縫）。為對上遊戲現有斜投影（`screen_x=x`、`screen_y=y+z`），物件 X 縮 1/√2，輸出 64×68，與舊 VOX 精靈同錨。
3. `tools/voxel_sprites.py` 的 `SKIP_VOX_REBAKE` 已加入 `floor_tile`，全量重烘不會覆寫 `floor_tile_0.png`。`src/floor_tile.vox` 原檔保留作回退。舊 VOX 精靈備份在 `src/_archive/floor_vox_sprites/floor_tile_0.png`。

試做過程與對照圖在工作區 `imdoing-art/store/glb_in/floor_trial/`（`floor_cream_v3_*`），不在本倉庫。

## 還原成舊 VOX 地磚

1. 把 `src/_archive/floor_vox_sprites/floor_tile_0.png` 複製回 `art/sprites/floor_tile_0.png`。
2. 從 `tools/voxel_sprites.py` 的 `SKIP_VOX_REBAKE` 拿掉 `"floor_tile"`。
3. 或者直接對 `floor_tile` 跑 `tools/voxel_sprites.py`（拿掉 skip 之後）從 `src/floor_tile.vox` 重烘。錨點應維持不變。
