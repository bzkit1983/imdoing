# 四個客人重做烘焙預覽

普通客人、安桃山武士、安桃山平民、安桃山商人的 rig 烘焙檢查圖（`art/customer-vox-bake`）。

審核後已拿掉這四個模型的側臉貼花／側眼，現況只用體素本體面容（16 向皆然）。現役客人 NPC 預設改用這四個重做模型（`USE_CUSTOMER_REMAKE`；舊模型仍保留），同時仍出現在外觀調整選單。

- `front_lineup_x4`：正面並排
- `all_idle16_game`：16 向 idle，遊戲比例（disp 0.542）
- `all_idle16_x2`：同一張，放大兩倍方便細看
- `*_idle16_game`／`*_idle16_x2`：各角色 16 向 idle
- `*_anims_x2`：13 動作檢查（k=0/4/8/12，第 0 幀）
- `sideeye_removed_compare`、`*_k4_sideeye_removed`、`*_k12_sideeye_removed`：拿掉側眼前（舊貼花，已棄用）與拿掉後（現況）對照，不是目前仍有側眼的產品狀態
