# 角色 A-pose 設計圖（Chibi + Voxel）

8 位精英員工的最終版轉面設計圖：窄 A-pose（手臂貼近身體，約 20°）。
每張包含 FRONT／BACK／SIDE（上排）與 TOP。用作角色 VOX 建模的參考，製作方法見
[character-vox-spec.md](../../systemdesign/character-vox-spec.md)。

| # | 角色 | 檔案 |
|---|---|---|
| 0 | 主角（獨立便利店店主） | ![](0_protagonist_apose.jpg) |
| 1 | Alan | ![](1_alan_apose.jpg) |
| 2 | 彌生 Yayoi | ![](2_yayoi_apose.jpg) |
| 3 | Sumi | ![](3_sumi_apose.jpg) |
| 4 | Griffin | ![](4_griffin_apose.jpg) |
| 5 | NUL | ![](5_nul_apose.jpg) |
| 6 | Ran | ![](6_ran_apose.jpg) |
| 7 | Mirror You | ![](7_mirror_you_apose.jpg) |
| 8 | Kiko | ![](8_kiko_apose.jpg) |

## 一般角色與主題外觀

| # | 角色 | id（若有） | 檔案 |
|---|---|---|---|
| 9 | 一般店員 | — | ![](9_clerk_apose.jpg) |
| 10 | 普通客人 | — | ![](10_customer_apose.jpg) |
| 11 | 安桃山客人：武士 | `customer_sengoku_samurai` | ![](11_sengoku_samurai_apose.jpg) |
| 12 | 安桃山客人：平民 | `customer_sengoku_civilian` | ![](12_sengoku_civilian_apose.jpg) |
| 13 | 安桃山客人：商人 | `customer_sengoku_merchant` | ![](13_sengoku_merchant_apose.jpg) |
| 14 | 主角戰國外觀 | `player_sengoku` | ![](14_protagonist_sengoku_apose.jpg) |

逐張設計說明（色碼、對應文件、已知左右不一致）見 [npc_design_notes.md](npc_design_notes.md)。主角設計：婚戒在左手、打價槍位置以正面為準。

註：AI 生成概念圖（2026-11-28），彌生已據此做出 VOX v4（75×60×120）。
