# 角色 A-pose 設計圖（Chibi + Voxel）

最終版轉面設計圖：窄 A-pose（手臂貼近身體，約 20°）。
每張包含 FRONT／BACK／SIDE（上排）與 TOP。用作角色 VOX 建模的參考，製作方法見
[character-vox-spec.md](../../systemdesign/character-vox-spec.md)。

逐張設計說明見 [npc_design_notes.md](npc_design_notes.md)。主角：婚戒在左手、打價槍位置以正面為準。
生成用 prompt 原文見 [prompts/](prompts/)。學生（#15）轉面圖由 Jackson 的 T-pose 改成窄 A-pose，沒有 a5／a6 prompt。

## 正面預覽

[![主角與精英員工正面預覽](previews/preview_elites.jpg)](previews/preview_elites.jpg)

[![店員、客人與主題外觀正面預覽](previews/preview_npcs.jpg)](previews/preview_npcs.jpg)

完整總覽：[preview_all.jpg](previews/preview_all.jpg)。點下面的縮圖可開該角色完整轉面圖。

## 主角與精英員工

| # | 角色 | 預覽 | 完整轉面圖 |
|---|---|---|---|
| 0 | 主角（獨立便利店店主） | [![主角](previews/0_protagonist_front.jpg)](0_protagonist_apose.jpg) | [0_protagonist_apose.jpg](0_protagonist_apose.jpg) |
| 1 | Alan | [![Alan](previews/1_alan_front.jpg)](1_alan_apose.jpg) | [1_alan_apose.jpg](1_alan_apose.jpg) |
| 2 | 彌生 Yayoi | [![彌生](previews/2_yayoi_front.jpg)](2_yayoi_apose.jpg) | [2_yayoi_apose.jpg](2_yayoi_apose.jpg) |
| 3 | Sumi | [![Sumi](previews/3_sumi_front.jpg)](3_sumi_apose.jpg) | [3_sumi_apose.jpg](3_sumi_apose.jpg) |
| 4 | Griffin | [![Griffin](previews/4_griffin_front.jpg)](4_griffin_apose.jpg) | [4_griffin_apose.jpg](4_griffin_apose.jpg) |
| 5 | NUL | [![NUL](previews/5_nul_front.jpg)](5_nul_apose.jpg) | [5_nul_apose.jpg](5_nul_apose.jpg) |
| 6 | Ran | [![Ran](previews/6_ran_front.jpg)](6_ran_apose.jpg) | [6_ran_apose.jpg](6_ran_apose.jpg) |
| 7 | Mirror You | [![Mirror You](previews/7_mirror_you_front.jpg)](7_mirror_you_apose.jpg) | [7_mirror_you_apose.jpg](7_mirror_you_apose.jpg) |
| 8 | Kiko | [![Kiko](previews/8_kiko_front.jpg)](8_kiko_apose.jpg) | [8_kiko_apose.jpg](8_kiko_apose.jpg) |

## 一般角色與主題外觀

| # | 角色 | id（若有） | 預覽 | 完整轉面圖 |
|---|---|---|---|---|
| 9 | 一般店員 | `clerk_base` | [![一般店員](previews/9_clerk_front.jpg)](9_clerk_apose.jpg) | [9_clerk_apose.jpg](9_clerk_apose.jpg) |
| 10 | 普通客人 | — | [![普通客人](previews/10_customer_front.jpg)](10_customer_apose.jpg) | [10_customer_apose.jpg](10_customer_apose.jpg) |
| 11 | 安桃山客人：武士 | `customer_sengoku_samurai` | [![武士](previews/11_sengoku_samurai_front.jpg)](11_sengoku_samurai_apose.jpg) | [11_sengoku_samurai_apose.jpg](11_sengoku_samurai_apose.jpg) |
| 12 | 安桃山客人：平民 | `customer_sengoku_civilian` | [![平民](previews/12_sengoku_civilian_front.jpg)](12_sengoku_civilian_apose.jpg) | [12_sengoku_civilian_apose.jpg](12_sengoku_civilian_apose.jpg) |
| 13 | 安桃山客人：商人 | `customer_sengoku_merchant` | [![商人](previews/13_sengoku_merchant_front.jpg)](13_sengoku_merchant_apose.jpg) | [13_sengoku_merchant_apose.jpg](13_sengoku_merchant_apose.jpg) |
| 14 | 主角戰國外觀 | `player_sengoku` | [![主角戰國](previews/14_protagonist_sengoku_front.jpg)](14_protagonist_sengoku_apose.jpg) | [14_protagonist_sengoku_apose.jpg](14_protagonist_sengoku_apose.jpg) |
| 15 | 學生 | `player_alt3` | [![學生](previews/15_student_front.jpg)](15_student_apose.jpg) | [15_student_apose.jpg](15_student_apose.jpg) |
| 16 | 小偷 | `thief` | [![小偷](previews/16_thief_front.jpg)](16_thief_apose.jpg) | [16_thief_apose.jpg](16_thief_apose.jpg) |
| 17 | 安桃山小偷 | `thief_sengoku` | [![戰國小偷](previews/17_thief_sengoku_front.jpg)](17_thief_sengoku_apose.jpg) | [17_thief_sengoku_apose.jpg](17_thief_sengoku_apose.jpg) |

註：AI 生成概念圖（2026-11-28／29）。彌生已據此做出 VOX v4（75×60×120）；烘焙成可選造型見 [PR #181](https://github.com/bzkit1983/imdoing/pull/181)。學生轉面圖由 Jackson 提供的 T-pose 設計圖改為窄 A-pose（2026-11-29）。小偷與戰國小偷轉面圖（2026-11-29）依遊戲內舊 `thief`／`thief_sengoku` 外觀重新設計，尚未建 VOX。麻煩客人不另出圖：測試版用該主題客人模型改色（見 [elitecustomer.md](../../systemdesign/elitecustomer.md) §造型）。重做 VOX（60×48×117）與對照圖見 [15_student_comparison.png](15_student_comparison.png)、[15_student_side_head_check.png](15_student_side_head_check.png)、[15_student_back_head_check.png](15_student_back_head_check.png)、[15_student_nape_check.png](15_student_nape_check.png) 與 `godot/game/art/src/player_alt3_remake.vox`（尚未替換現役 `player_alt3.vox`；已用新 id `player_alt3_remake` 烘焙作預覽）。 一般店員基礎款重做 VOX（60×48×111）與對照圖見 [9_clerk_comparison.png](9_clerk_comparison.png)、[9_clerk_front_check.png](9_clerk_front_check.png)、[9_clerk_back_check.png](9_clerk_back_check.png)、[9_clerk_side_check.png](9_clerk_side_check.png)、[9_clerk_three_quarter_check.png](9_clerk_three_quarter_check.png) 與 `godot/game/art/src/clerk_base.vox`（canonical 未改色來源，id `clerk_base` 仍作預覽／未啟用）。現役 `clerk_cashier`／`clerk_restock`／`clerk_security`／`clerk_cleaner` 已改用此體型，並依舊 v1.5 Q 採樣的崗位色只重上 polo 與棒球帽（收銀藍／補貨綠／保安深色／清潔黃）；拖把、徽章、圍裙此輪不加。舊模型備份於 `godot/game/art/src/_archive/clerk_v1.5_q/`。對照見 [bake_clerk_roles_old_vs_new.png](bake_clerk_roles_old_vs_new.png)、[bake_clerk_roles_lineup.png](bake_clerk_roles_lineup.png)、[bake_clerk_roles_swatches.png](bake_clerk_roles_swatches.png)。 #195 修帽（帽冠蓋住頭頂但比 #194 小、帽簷改成正中伸出 10 格、兩側收窄的新月形並微下傾）：16 向 k 幀對照（#194｜#196 第一版｜最終版） [clerk_cap_fix_kframes_cashier_head.png](clerk_cap_fix_kframes_cashier_head.png)、[clerk_cap_fix_kframes_four_roles.png](clerk_cap_fix_kframes_four_roles.png)，Godot 實機 [正面](clerk_cap_fix_godot_front.png)／[側面](clerk_cap_fix_godot_side.png)／[錨點](clerk_cap_fix_godot_anchors.png)，VOX 轉面 [clerk_cap_fix_vox_views.png](clerk_cap_fix_vox_views.png)。

## 烘焙檢查圖（rig bake，待審）

七位精英、學生重做預覽、一般店員基礎款來源與現役四崗位（基礎款體型＋崗位改色）用 `tools/voxel_rig_bake.py` 烘焙，共用 `disp` 0.542，保留相對身高。

- [bake_lineup.png](bake_lineup.png)：遊戲比例並排（正面 k=0），含彌生、現役學生、一般店員基礎款來源、四個現役崗位（改色後）；[bake_lineup_k2.png](bake_lineup_k2.png) 為斜前方 k=2
- [bake_godot_lineup.png](bake_godot_lineup.png)：Godot 4.7.2 用遊戲的 `Vox` 載入器實際顯示（上排 idle，下排各種崗位動作）
- 各角色動作表（idle／walk／checkout／walk_carry／restock／fight／clean × 面向 0／4／8／12，全解析 1 voxel＝1px）：[Alan](bake_alan_anims.png)、[Sumi](bake_sumi_anims.png)、[Griffin](bake_griffin_anims.png)、[NUL](bake_nul_anims.png)、[Ran](bake_ran_anims.png)、[Mirror You](bake_mirror_you_anims.png)、[Kiko](bake_kiko_anims.png)、[學生重做](bake_player_alt3_remake_anims.png)、[一般店員基礎款](bake_clerk_base_anims.png)、[收銀](bake_clerk_cashier_anims.png)、[補貨](bake_clerk_restock_anims.png)、[保安](bake_clerk_security_anims.png)、[清潔](bake_clerk_cleaner_anims.png)
