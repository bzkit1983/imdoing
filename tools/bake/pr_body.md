<!--
這是 PR #184（七位精英＋學生重做烘焙）的描述範本。開新的烘焙 PR 時可複製改寫：
把 commit SHA、檢查圖路徑、身高表、回歸與測試結果換成這一次的數字。
不要原封不動沿用這裡的 SHA 和結論。
-->

**請勿合併，待審**（Jackson 審核後才合併）

把七位精英員工和學生重做模型用彌生同一套分件 rig 全解析烘焙進遊戲。彌生當精英店員時也改用她自己的模型 `player_yayoi`。

![遊戲比例並排](https://github.com/bzkit1983/imdoing/raw/fd61406/docs/concepts/elite-apose/bake_lineup.png)

Godot 4.7.2 用遊戲的 `Vox` 載入器實際顯示（上排 idle，下排崗位動作）：

![Godot 實機顯示](https://github.com/bzkit1983/imdoing/raw/fd61406/docs/concepts/elite-apose/bake_godot_lineup.png)

## 身高（共用 disp 0.542，保留相對身高）

沒有逐一拉到同高，全部用彌生的倍率 0.542，所以 NUL 矮、Ran 高。

| 角色 | 精靈 id | 體素高 | 站高（×0.542） | 正面精靈高 |
|---|---|---|---|---|
| 彌生（參考） | `player_yayoi` | 120 | 65px | 73.7px |
| Alan | `alan` | 117 | 63.4px | 72.1px |
| Sumi | `sumi` | 111 | 60.2px | 66.1px |
| Griffin | `griffin` | 105（含角） | 56.9px | 63.4px |
| NUL | `nul` | 90 | 48.8px | 56.9px |
| Ran | `ran` | 126 | 68.3px | 76.4px |
| Mirror You | `mirror_you` | 108 | 58.5px | 64.0px |
| Kiko | `kiko` | 111 | 60.2px | 77.0px（頭後髮髻在斜視角會加高） |
| 學生重做 | `player_alt3_remake` | 117 | 63.4px | 71.0px |

「正面精靈高」是斜俯視投影下從腳到畫面最高點的高度，所以比站高多一點。參考：現役學生 69px、一般店員 72px。

## 動作

每位都有玩家同款 13 個動作（idle、walk、run、dash、clean、fight、checkout、slip、down、restock、walk_carry、cast、deliver），共 41 幀 × 16 向 = 656 幀，再加 16 張靜態圖。所有精英崗位要用的動作都有。

## 各角色備註

- **Alan**：手臂斜切，包含白色短袖，揮手時袖子跟著動。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_alan_anims.png)
- **Sumi**：闊袖在 A-pose 時貼著身體。外側的袖和手會動，靠身體那一條白袖邊留在身上。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_sumi_anims.png)
- **Griffin**：尾巴放在身體部件，跟著身體轉向和前傾，不會被腿切走。角和耳朵在頭上，沒有被裁到。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_griffin_anims.png)
- **NUL**：最矮，約 49px。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_nul_anims.png)
- **Ran**：最高，約 68px。急救箱跟著右手動。長大衣下擺跟著兩腿分開擺動。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_ran_anims.png)
- **Mirror You**：[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_mirror_you_anims.png)
- **Kiko**：[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_kiko_anims.png)
- **學生重做**：用新 id `player_alt3_remake` 烘焙作預覽，`rig.json` 直接指向 `art/src/player_alt3_remake.vox`，沒有複製模型。沒有放進 Look 目錄。現役的 `player_alt3.vox`、`player_alt3` 精靈和 `character_standard_id` 都沒動，要換掉要等你同意。[動作表](https://github.com/bzkit1983/imdoing/blob/art/rig-bake-elites-student/docs/concepts/elite-apose/bake_player_alt3_remake_anims.png)

## 改動

- `tools/voxel_rig_bake.py`：
  - `rig.json` 新增 `mirror_y`：voxkit 做的模型臉朝 −Y，烘焙時翻成遊戲用的 +Y。
  - 新增 `arm_cut_profile`：手臂沿 A-pose 斜切。
  - 新增 `body_boxes`／`part_boxes`。
  - 新增 `props_exclude_blue`，預設 true，所以彌生的結果不變。
  - 畫布放大：`CANVAS_R` 72→96、`CANVAS_TOP` 165→185。原本 Ran 和 Kiko 的 down 動作會貼到畫布邊。沒被裁到的幀，輸出像素完全相同（已比對彌生、Kiko、Alan 的幀）。
  - 幀貼到畫布邊時會印 WARNING。這次最終烘焙沒有出現。
- `elite_clerk_catalog.gd`：七位精英的 `model_id` 改成自己的 id，彌生改成 `player_yayoi`。沒有加進 `skin_catalog`。
- `catalog.json`：新增 8 個條目。
- `tools/voxel_sprites.py`：遇到有 `rig/{id}.rig.json` 的 `art/src/{id}.vox` 就跳過，避免重跑時覆蓋 `player_alt3_remake` 的靜態圖。
- `tools/test_character_anims.py`：加入這 8 個 id。
- 文件：`appearance.md`、`eliteclerk.md`（不再暫用 `clerk_*`）、`rig/README.md`、`voxel-hires-scale-plan.md`，以及 `docs/concepts/elite-apose/` 的檢查圖。

## 檢查

- **回歸**：烘焙前後所有既有精靈 PNG／`.import`（`player*`、`clerk_*`、`customer*`、`thief*`、`player_yayoi`）位元組完全相同。`anchors.json` 和 `anim_manifest.json` 只有新增，舊的 key 都沒改。
- `python3 tools/test_character_anims.py`：OK，194 個動作槽。
- `python3 tools/run_ci_static.py`：OK。
- Godot 套件（`RUN_GODOT_TESTS=1`）：45 個跑了，5 個失敗。失敗的是 dark_side、shadow_clone、skill_cast、skill_scenario、xbox_pad。乾淨的 origin/main 有完全相同的失敗，是原本就有的問題，跟這個 PR 無關。`elite_clerk_ops` 通過。
- Godot headless 開機：沒有錯誤。
