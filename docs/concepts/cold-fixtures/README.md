# 涷櫃／雪櫃／補貨倉／貨箱（Rodin GLB → 平滑烘焙）

> PR 狀態：請勿合併，待審。`docs/concepts/cold-fixtures/cold_check_all.jpg` 是同一張總覽檢查圖（上列＝main 舊版，下列＝本 PR，遊戲 px ×3，紅框＝佔地）。

## 來源（`src_glb/`，Jackson 提供、Hyper3D Rodin，已授權可商用放入遊戲）
| 檔案 | 用途 | 烘焙目標（voxel，128 voxel＝64 px＝1 格） |
|---|---|---|
| `shelf_frozen_empty.glb` | 涷櫃（玻璃門直立式）| 256×128×307（2×1 佔地，24 件） |
| `shelf_ice_empty.glb` | 雪櫃（臥式）| 256×128×64（前牆 0.5 格），24 件 |
| `restock_frozen_empty.glb` / `restock_ice_empty.glb` | 補貨倉（3 板）| 256×256×**192**（2×2 佔地；192 才放得下 48 voxel 貨箱）|
| `box_frozen.glb` / `box_ice.glb` | 手持／堆疊貨箱 | 64×64×48 |

Rodin 不理會 bbox，所以三軸各自獨立縮放到上表（見 `tools/cold_fixtures/cold_layout.py`）。**平滑烘焙，不做 s2b／方塊化，無黑描邊。**

## 重烘（本機 Blender，不上網、不用 Rodin API）
```
/tmp/blender -b -P tools/cold_fixtures/cold_bake.py -- <fixture> docs/concepts/cold-fixtures/src_glb/<glb> <raw_out_dir>
python3 tools/cold_fixtures/cold_compose.py <fixture> <raw_out_dir> godot/game/art      # shelf_* → layered_shelf/，其他 → raw 精靈＋anchors
python3 tools/cold_fixtures/cold_install.py . <raw_bake_root>                            # restock_*／box_*：封存舊檔、複製、合併 anchors.json、GLB_BAKED
python3 tools/cold_fixtures/cold_imports.py .                                            # .import
python3 tools/cold_fixtures/cold_check_all.py . out.jpg                                  # 總覽檢查圖
```
`ONLY_OVERLAY=1` 只重烘玻璃門／冰蓋疊層。

## 分層貨架（`shelf_frozen`、`shelf_ice`，`model_base`）
與乾貨架同一套 `layered_shelf.gd`：底 → 每塊板（貨品遠→近，再蓋該板的 occluder）→ **新：最後一層半透明 overlay**（涷櫃玻璃門／雪櫃冰蓋，由程式生成的幾何，不是 GLB 的一部分；從背面看不到就沒有 overlay，`slots.json` 的 `shelf.overlay` 為空字串）。`SLOTS_PER_BOARD` 8→12（雪櫃每層 12 格）。貨品精靈沿用 main 的 `art/layered_shelf/goods/f{k}/`。乾貨架不受影響。
- 涷櫃：3 板×（前 4＋後 4）＝24，x＝±26／±78（內襯 ±95.4），中柱 x＝0 不放貨。
- 雪櫃：2 層（下層 z＝27、虛擬上層 z＝49）×前後 2 行×6 列＝24。

## 補貨倉／貨箱
**烘焙時隱藏的 mesh（Jackson 選的方案，GLB 檔本身不改，見 `cold_layout.HIDE`）**：`restock_frozen` 隱藏 `Crown deck`（整塊頂板）；`restock_ice` 隱藏 `Rear closure`、`Left end wall`、`Right end wall`（`Lintel` 是第 3 塊板，保留）。45° 視角下，上面有板的那層只看得到最前排（板擋住更深的），所以被蓋住的層放前排靠邊；最上層無遮擋，放兩排。涷櫃隱藏頂板後只剩 2 塊實板（Plinth、Middle），Middle 變成最上層。**Jackson 已確認：`restock_frozen` 保持 2 塊板、最多 9 箱；`restock_ice` 3 塊板、12 箱**（`cold_layout.RESTOCK_CAPACITY`）。`cold_bake.py` 在設 `LOADED_BOX_GLB=<box glb>` 時另出 `loaded_f<k>.png`（放箱檢查圖，只用於檢查、不安裝）。
`restock_frozen_{0..3}`／`restock_ice_{0..3}`（128×224，2×2 佔地 anchors fw/fh＝128）**取代**舊 VOX 版；舊 PNG 備份於 `godot/game/art/src/_archive/cold_vox_sprites/`，`tools/voxel_sprites.py` 的 `GLB_BAKED` 已加兩個 id，全量重烘不會覆蓋。還原：把備份複製回 `art/sprites/` 並從 `GLB_BAKED` 移除。`box_frozen_0`、`box_ice_0`（32×56）是**新 id**，只有精靈和 anchors，尚未接進遊戲。

## 已知限制
見 PR 描述。
