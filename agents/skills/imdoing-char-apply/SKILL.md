---
name: imdoing-char-apply
description: >-
  把烘焙好的 imdoing 角色接進遊戲：catalog.json 條目、精英店員 model_id、Look 外觀
  skin_catalog（只限玩家外觀）、test_character_anims、文件與遊戲內檢查。當新角色或重做模型
  烘焙完要在遊戲裡出現、要換掉現役模型（需 Jackson 同意）、或要讓某角色改用自己的模型時使用。
---

# 步驟 6：套用到遊戲角色

## 先問清楚用途（決定改哪裡）

| 用途 | 改哪裡 | 例子 |
|---|---|---|
| 精英店員在店裡的樣子 | `godot/game/scripts/session/elite_clerk_catalog.gd` 該條的 `"model_id"` | 七位精英改用自己的 id；彌生店員改 `player_yayoi` |
| 玩家 Look 頁可選外觀 | `godot/game/scripts/session/skin_catalog.gd` 的 `ENTRIES`＋`name_key` 文案 | `player_yayoi` |
| 取代現役角色 | 換來源 `.vox`／id 對應——**要 Jackson 明確同意** | 學生重做 → `player_alt3`（未同意前不動） |
| 新主角取代 `player` | 同上，要同意，還要看 `character_standard_id` | Jackson 已決定新主角取代 player，執行前仍要給他看烘焙結果 |
| NPC（客人、店員、戰國客人） | 對應的 spawn／catalog id，常是同一模型換色 | 趕時間／慢吞吞客人只改顏色 |

精英**不要**加進 `skin_catalog`（#184 的決定）。預覽用 id（`player_alt3_remake`）不進 Look 目錄，也不該進匯出包（issue #189）。

GLB 預覽則是例外：以新 id 加進 Look（例如 `alan_glb`「阿蘭（GLB 預覽）」、`player_glb`「新主角（GLB 預覽）」），來源在 `godot/game/art/src/glb/`，詳細步驟見 `imdoing-glb-bake`。**不要**用預覽取代現役 `player`、`player_remake` 或對應 NPC，除非 Jackson 明確同意。

## 必改檔案

1. `godot/game/art/catalog.json`：在對應 group 加條目
   ```json
   {"id": "<id>", "name": "精英·阿蘭", "file": "rig/<id>.vox", "size": [60, 48, 117],
    "voxels": 99806, "note": "全解析分件 rig 烘焙，tools/voxel_rig_bake.py；disp 0.542；無描線、AO 柔光。"}
   ```
   不要動 `godot/alpha_v0_1/`（凍結）。
2. `tools/test_character_anims.py`：`REQUIRED["<id>"] = _PLAYER_ANIMS`。
3. 依用途改 `elite_clerk_catalog.gd` 的 `model_id` 或 `skin_catalog.gd`。
4. Look 外觀的顯示名稱：加 `skin.<id>` 到 `godot/game/locale/strings.csv`，四欄 `zh_TW,en,zh_CN,ja` 都要填（讀 repo 的 `agents/skills/i18n-content/SKILL.md`），不可寫死在 `.gd`。
5. 文件：
   - `docs/systemdesign/appearance.md`（角色表的狀態）
   - `docs/systemdesign/eliteclerk.md`（精英用哪個模型）
   - `godot/game/art/src/rig/README.md`（尺寸、體素、色差、身高、備註）
   - `docs/alpha/voxel-hires-scale-plan.md`（補記全解析 rig 角色）
   - `docs/concepts/elite-apose/README.md`（烘焙檢查圖連結）
6. 動到 `elite_clerk_catalog.gd` 等程式時，注意巨石檔規則（`docs/alpha/monolith-merge-gate.md`）；這步通常不需要碰巨石檔。

## 測試（宣稱完成前一定跑）

```bash
python3 tools/test_character_anims.py        # 動作槽齊全
python3 tools/run_ci_static.py               # 和 GitHub CI 同一道門，FAIL 要修
# 先設 GODOT 指向本機 Godot 4.7.2（未設時 tools/_godot_headless.py 會再試常見路徑）
RUN_GODOT_TESTS=1 GODOT="$GODOT" python3 tools/run_ci_static.py
"$GODOT" --headless --path godot/game --quit   # 開機無錯
```
- Godot 套件若有失敗，先在乾淨的 `origin/main` 跑同一組；#184 時 dark_side、shadow_clone、skill_cast、skill_scenario、xbox_pad 五個在 main 上本來就失敗，要在 PR 寫明「與本 PR 無關」。
- `elite_clerk_ops` 一定要過（精英崗位動作）。

## 遊戲內檢查

- Godot 用遊戲的 `Vox` 載入器擺 lineup 截圖：idle 一排＋checkout／restock／fight／clean／walk_carry 一排。
- 確認身高差有保留（NUL 矮、Ran 高），沒有被拉同高。
- 已知待處理（等所有角色設計和 VOX 完成後才做，不要在這步順手做）：
  - #185 精英 model_id／動作有沒有寫死 `clerk_*`
  - #186 舊存檔遷移與多人同步
  - #187 資源容量和效能（anchors.json 變大）
  - #188 依新身高調整點選範圍、頭頂 UI、陰影
  - #189 `player_alt3_remake` 不進匯出包

## 取代現役模型（只在 Jackson 同意後）

1. 先備份：舊 `.vox` 和舊精靈另存（例如 `art/src/_archive/` 或 PR 描述記下舊 md5；現役學生 `player_alt3.vox` md5 `e4373b1919a5dd23304c74a15d3ea23b`）。
2. 告訴他外觀差異（例如學生會變瘦：寬約 45px → 33px）。
3. 換來源、重烘該 id、跑全部測試、截圖對照新舊。
4. 預覽 id 的精靈和 catalog 條目在取代後移除或標成未啟用。

## 交付

和烘焙放同一個 PR，PR 描述列出：改了哪些檔、精英／Look 哪些改用新模型、哪些現役沒動、測試結果（含 main 上原本就失敗的項目）、遊戲截圖。標「請勿合併，待審」。
