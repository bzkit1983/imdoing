# 自建角色 GLB

此目錄放 Jackson 提供、已授權可商用放入遊戲的角色 GLB，供 `tools/glbkit/` 本機 Blender 烘焙用。不上網、不經第三方服務。

- `alan_glb.glb`：阿蘭試驗模型（#210 Phase 0）。Look 預覽 id 為 `alan_glb`，**不**取代現役 `alan`。
- `player_glb.glb`：新主角（已綁 Mixamo 風格骨架與 10 段內建動畫）。Look 預覽 id 為 `player_glb`，**不**取代現役 `player` 或 `player_remake`。Jackson 提供，已授權可商用放入遊戲。此造型單獨使用 `yaw_sign=+1`（面向移動方向），其他角色維持預設 `-1`。
- `yummy_truck_glb.glb`：妹妹的 Yummy Cat Express 貨車（隱藏 NPC／Look 預覽／小遊戲用）。Jackson 提供，含 `MOTION_RIG` 骨架與 5 段內建動畫（`rollout`／`load`／`unload`／`park`／`arrival`）。Look 預覽 id 為 `yummy_truck_glb`，**不**取代任何現役角色。此造型單獨使用 `yaw_sign=+1`（車頭朝行進方向），站高 `--height 78`（含貓耳約 42.3 px）。現有 `tools/glbkit/bake.py` 的 Mixamo 蒙皮路徑不適用，請用 `tools/glbkit/truck_skinned_bake.py` 重烘，再以 `bake.py --finalize-only` 裁切寫入精靈。
- `door_glb.glb`：Rodin 生成的店門（雙開玻璃自動門，石框＋綠色門楣，87 個網格、10 種單色材質、無貼圖／骨架／動畫）。Jackson 提供，已授權可商用放入遊戲。**取代**現役 `door_0..3`（舊 VOX 版備份於 `art/src/_archive/door_vox_sprites/`，`door.vox` 原檔未動，`tools/voxel_sprites.py` 以 `GLB_BAKED` 跳過它，全量重烘不會覆寫）。用 `tools/door_glb_bake.py` 重烘（本機 Blender，不走 glbkit 骨架路徑）。**平滑烘焙，不方塊化**（Jackson 決定：家私預設不做 voxel／s2b）。朝向 0 = 店內面（GLB +Y），朝向 2 = 店外面（GLB -Y）。狀態：`door`（關）、`door_o1`／`door_o2`／`door_o3`（左右門扇滑開 1/3、2/3、全開），由 `scripts/store_door.gd` 在門口有人時播放。
- `cashier_glb.glb`：收銀機（Hyper3D Rodin，Jackson 提供）。烘焙成 4 向精靈 `register_glb_0..3`（`tools/glb_props/`，本機 Blender，平滑烘焙，不方塊化），`world_build.gd` 的 `CASHIER_MODEL_ID` 指向它；舊 `register_*`（VOX）原檔保留，把常數改回 `"register"` 即還原。
