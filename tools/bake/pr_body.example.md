<!--
烘焙 PR 描述範本。複製後把所有 <佔位符> 換成這一次的內容。
不要沿用舊 PR 的 SHA、身高表或測試結論。
-->

**請勿合併，待審**（Jackson 審核後才合併）

<一句話說明這次烘焙了哪些角色、用哪套 rig、遊戲裡改了什麼。>

![遊戲比例並排](https://github.com/bzkit1983/imdoing/raw/<commit>/docs/concepts/elite-apose/bake_lineup.png)

Godot <version> 用遊戲的 `Vox` 載入器實際顯示（上排 idle，下排崗位動作）：

![Godot 實機顯示](https://github.com/bzkit1983/imdoing/raw/<commit>/docs/concepts/elite-apose/bake_godot_lineup.png)

## 身高（共用 disp 0.542，保留相對身高）

沒有逐一拉到同高，全部用彌生的倍率 0.542，所以相對身高差會保留。

| 角色 | 精靈 id | 體素高 | 站高（×0.542） | 正面精靈高 |
|---|---|---|---|---|
| 彌生（參考） | `player_yayoi` | 120 | 65px | 73.7px |
| <角色> | `<id>` | <voxel_h> | <stand_px> | <sprite_px> |

「正面精靈高」是斜俯視投影下從腳到畫面最高點的高度，所以比站高多一點。

## 動作

<每位有哪些動作、幀數與面向；例如：13 個動作、41 幀 × 16 向、加靜態圖。>

## 各角色備註

- **<角色>**：<分件／道具／已知限制>。[動作表](https://github.com/bzkit1983/imdoing/blob/<branch>/docs/concepts/elite-apose/bake_<id>_anims.png)

## 改動

- `<path>`：<這次改了什麼>。
- 文件：<改了哪些 md／檢查圖>。

## 檢查

- **回歸**：<既有精靈 PNG／`.import` 是否位元組相同；`anchors.json`／`anim_manifest.json` 是否只有新增 key>。
- `python3 tools/test_character_anims.py`：<結果>。
- `python3 tools/run_ci_static.py`：<結果>。
- Godot 套件（`RUN_GODOT_TESTS=1`）：<通過數／失敗數；若失敗，註明乾淨的 origin/main 是否本來就有同樣失敗>。
- Godot headless 開機：<有無錯誤>。
