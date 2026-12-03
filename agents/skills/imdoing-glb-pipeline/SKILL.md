---
name: imdoing-glb-pipeline
description: >-
  imdoing 角色從 GLB 到遊戲精靈的總流程入口。當 Jackson 提供角色 GLB、要檢查骨架或內建動畫、
  用本機 Blender／glbkit 烘焙（焙烘）、修面向或 yaw-sign、或把 GLB 預覽接進 Look 頁時，
  先讀這份，再進 imdoing-glb-intake、imdoing-glb-anim、imdoing-glb-bake。
  與 VOX 流程（imdoing-char-*）並列，不取代它。關鍵字：GLB、glbkit、蒙皮、Mixamo、阿蘭 GLB、新主角 GLB。
---

# imdoing GLB → 烘焙流程（總覽）

這套流程是從阿蘭 `alan_glb`（PR #211）與新主角 `player_glb`（PR #212、面向修正 #213）實際做過的步驟整理出來的。體素角色仍走 `imdoing-char-pipeline`。來源是 GLB 時走這份，不要改用 `tools/voxel_rig_bake.py`，也不要呼叫第三方模型或自動綁骨服務。

還沒有設計圖的角色，先用 `imdoing-char-design-sheet` 出定稿轉面圖；GLB 收件時要拿它對照。

## 流程與關卡

| # | 步驟 | Skill | 產出 | Jackson 關卡 |
|---|---|---|---|---|
| 1 | 收件並檢查 GLB | `imdoing-glb-intake` | 收件報告（骨架、蒙皮、內建動畫） | 檔案宣稱有 rig 但沒有骨架時，請他重新匯出，不要自行自動綁骨交差 |
| 2 | 對應／補寫 13 個遊戲動作 | `imdoing-glb-anim` | 內建片段對照表，或缺的動作在同一套骨骼上自寫 | 動作明顯不像（手飛脫、補貨手位不對）要先修再烘焙交付 |
| 3 | 本機 Blender 烘焙與品管 | `imdoing-glb-bake` | 精靈 PNG、`anchors.json`、`anim_manifest.json`、檢查圖 | PR 待審；面向／左右問題先對照再決定只改哪個 id |
| 4 | 套用到遊戲（預覽） | `imdoing-char-apply` | Look `ENTRIES`、文案、`test_character_anims` | **新預覽不可取代現役 `player`、`player_remake` 或對應 NPC，除非他明確同意** |
| 5 | Git／PR | `imdoing-char-git` | PR 標「請勿合併，待審」 | **合併只在他明確說「合併 #N」之後** |

驗收語氣仍照 `imdoing-char-review`：先自己看完檢查圖，誠實列出限制，等他收貨；收貨≠合併。

## 不可違反的規則

1. 回覆 Jackson 一律用繁體中文。
2. 美術與烘焙在本機做，不派 Cloud agent（除非他點名某個 issue）。不上網、不經 Meshy／Tripo 或其他第三方 API。issue #209 是計畫存檔，未批准不要開工。
3. 只用本機官方 Blender（此 box 預設 `BLENDER=/tmp/blender`，5.2 LTS，EEVEE 無介面）。在其他機器上先確認 `BLENDER` 環境變數，不要照抄這個路徑。`tools/glbkit/` 是唯一烘焙工具。
4. GLB 來源、glbkit、烘焙精靈、Look／catalog／遊戲程式 → 開 PR，標「請勿合併，待審」。不自行合併、不 force-push、不碰有未提交改動的主 clone（此 bot／box 預設是 `/workspace/imdoing`）。在其他機器上先確認工作副本路徑，不要照抄。每次從 `origin/main` 開新 worktree。
5. 新預覽用新 id（如 `alan_glb`、`player_glb`），不要覆蓋現役來源或現役精靈。
6. 烘焙合約與體素烘焙相同，不可改畫布或 `disp` 來遷就高舉手：`disp` 0.542、16 向、相機 `(0, -1, -1)`、`CANVAS_R` 96、`CANVAS_TOP` 185、`SIDE_CARDINAL_BIAS` 20°。
7. 交付前跑 `check_frames.py`，裁切與肢體分離都必須是 0；並自己看過檢查圖。
8. 未點名不要順手做的項目（例如 `player_sengoku`、issue #185–#189、改球棒數量）維持原狀。

## 兩條技術路徑（烘焙時自動選擇）

| 路徑 | 何時 | 做法 |
|---|---|---|
| 蒙皮（優先） | GLB 含 Armature 與 `JOINTS`／`WEIGHTS` | 用角色自己的骨骼；適合的內建動畫對到遊戲動作，其餘在同一套骨骼上自寫。不要拆件，不要套用 Armature 修改器。 |
| 分件 | 只有分件網格、沒有可用蒙皮 | 依網格名稱分組，接到肩／肘／髖／膝空物件。沒有肘／膝關節時，舉手動作會手腳飛脫或手位不對，要先補關節再重調 13 個動作。 |

## 品質基準

- 視覺目標仍是彌生 Yayoi v4 與現役體素精靈的可讀剪影，不是寫實 3D。預設風格 `soft`（柔和主光）；另有 `ao`、`flat`，Phase 0 比較後採用 soft。
- 站高跟對照角色：阿蘭預覽用預設 `--height 117`（約 63.4 px）；新主角預覽用 `--height 128`（約 69.4 px，對齊 `player_remake`）。不逐一拉到同高，不做全遊戲重新縮放。
- 面向：k=0 正面／南、k=4 東（`Vector2.RIGHT`）、k=8 背面、k=12 西。預設 `yaw_sign=-1`（與體素／`alan_glb` 相同，k=4 為前 3/4，臉朝畫面左）。`player_glb` 單獨用 `+1`，讓臉朝移動方向。這是繞垂直軸旋轉，不是左右鏡像。未經他同意，不要改其他角色的面向慣例。
- 已知常見限制要誠實寫：頭髮偏蓬、光影略偏 3D、待機幾乎靜止、正面走路雙腿重疊、補貨沒有高架伸手、施法幅度偏小、戰鬥可能是踢擊而不是揮拳。道具與設計圖不符（例如背上球棒數量）先問，不要擅自改模型。

## 主要位置

| 東西 | 路徑 |
|---|---|
| 烘焙工具 | `tools/glbkit/`（`intake.py`、`bake.py`、`blender_bake.py`、`skinned.py`、`check_frames.py`、`constants.py`） |
| 工具說明 | `tools/glbkit/README.md`（合約數字以原始碼為準） |
| 來源 GLB | `godot/game/art/src/glb/<id>.glb`，說明見該目錄 `README.md` |
| 精靈輸出 | `godot/game/art/sprites/<id>_*.png`，並更新 `anchors.json`、`anim_manifest.json`、`.import` |
| Look 條目 | `godot/game/scripts/session/skin_catalog.gd` 的 `ENTRIES` |
| 顯示名稱 | `godot/game/locale/strings.csv` 的 `skin.<id>`（四語都要填） |
| 已落地預覽 | `alan_glb`「阿蘭（GLB 預覽）」；`player_glb`「新主角（GLB 預覽）」 |

## 開工前

1. `git fetch origin`，從 `origin/main` 開 worktree（見 `imdoing-char-git`）。
2. 確認 Blender 可執行：`$BLENDER -b --version`。
3. 對新 GLB 先跑收件，再決定走蒙皮還是分件，不要假設檔名或「已綁骨」匯出一定含骨架。
4. 每次給 Jackson 的訊息：做了什麼、原因、沒動到什麼（尤其現役 `player`／`player_remake`）、檢查數字、已知限制、PR 連結（未合併）、要他決定什麼。
