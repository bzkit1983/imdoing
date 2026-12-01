---
name: imdoing-char-pipeline
description: >-
  imdoing（bzkit1983/imdoing）角色美術總流程入口。當要為任何角色或 NPC 做新外觀、
  重做 VOX、修設計圖、烘焙精靈或把新模型接進遊戲時，先讀這份，決定現在在哪一步、
  下一步讀哪個 imdoing-char-* skill，以及哪裡要等 Jackson 拍板。
  關鍵字：設計圖、A-pose、VOX、voxkit、GLB、glbkit、rig、bake、焙烘、精英、學生、彌生、NPC 外觀。來源是 GLB 時改走 imdoing-glb-pipeline。
---

# imdoing 角色美術流程（總覽）

這套流程是從彌生 v4、學生重做（T-pose → A-pose，四輪修改加頸後修正）、七位精英、
PR #181／#182／#183／#184 實際做過的步驟整理出來的。每一步都有自己的 skill，這份只負責排次序和關卡。

## 另一條路：來源是 GLB

當 Jackson 提供角色 GLB（不是 VOX）時，不要走下面步驟 2–5 的 voxkit／`voxel_rig_bake.py`，改走 `imdoing-glb-pipeline`：收件 → 對應／補寫 13 個動作 → 本機 `tools/glbkit` 烘焙 → 以新 id 做 Look 預覽。現役模型仍須他明確同意才可取代。Git 規則同一份 `imdoing-char-git`。

## 流程與關卡

| # | 步驟 | Skill | 產出 | Jackson 關卡 |
|---|---|---|---|---|
| 1 | 設計圖收件／改窄 A-pose／修圖（沒圖的新角色先用 `imdoing-char-design-sheet` 生成） | `imdoing-char-sheet` | `docs/concepts/elite-apose/NN_<id>_apose.jpg` | 設計圖直接進 main（t55u），但要給他看；圖有錯先改圖再建模 |
| 2 | VOX 建模（voxkit） | `imdoing-char-vox` | `.vox`＋檢查圖 | 無（自檢全過才交） |
| 3 | 交付與驗收迴圈 | `imdoing-char-review` | PR＋檢查圖＋報告 | **「收貨」才算過**；「不收貨」回到 2 |
| 4 | 定義 rig 分件 | `imdoing-char-rig` | `rig/<id>.rig.json` | 無（併入 5 的 PR 一起審） |
| 5 | 烘焙精靈 | `imdoing-char-bake` | `art/sprites/<id>_*.png`、anchors、manifest | PR 待審 |
| 6 | 套用到遊戲角色 | `imdoing-char-apply` | catalog、model_id、Look skin、測試 | **換掉現役模型要他明確同意** |
| 7 | Git／PR 規則（每一步都適用） | `imdoing-char-git` | commit／PR | **合併只在他明確說「合併 #N」之後** |

次序規則：
- 一個角色走完 2→3 收貨後，才進 4→5。多個角色可以並排做 VOX，但烘焙要等全部收貨再一起做（#184 的做法）。
- 有圖錯（例如戰國圖的刀、算盤、戒指）一律**先改圖再建模**（Jackson 決定）。
- 沒有設計圖的角色（小偷、頭目等）先出設計圖（做法見 `imdoing-char-design-sheet`），不要直接從舊小模型建模。麻煩客人不另建模型：測試版用該主題客人模型改色；Beta／正式版才為各主題另詳細設計。

## 不可違反的規則

1. 回覆 Jackson 一律用繁體中文。
2. 美術工作（含為美術改 code）由 Grok Bot 自己做，不派 Cursor（t45u）；Cloud agent 只用在他點名的 issue。
3. 設計圖、文件 → 直接進 main（worktree，push `HEAD:main`）。VOX、烘焙、遊戲 code → 開 PR，標「請勿合併，待審」。
4. 永不自行合併 PR、永不 force-push、不碰有未提交改動的主 clone（此 bot 上是 `/workspace/imdoing`）。
5. 每次重建都要做回歸：其他角色的 `.vox` 位元組完全相同（`cmp`），既有精靈 PNG 位元組完全相同。
6. 現役來源（如 `player_alt3.vox`）不覆蓋；先用新 id（如 `player_alt3_remake`）做預覽，等他同意才換。
7. 交付前自己看過每一張檢查圖，誠實列出仍和設計圖不同的地方。
8. 不做全遊戲重新縮放；新角色共用 `disp` 0.542，保留相對身高。

## 品質基準（Jackson 已定）

- 彌生 Yayoi v4 是目標品質（repo 來源：`godot/game/art/src/rig/player_yayoi.vox`）。
- 正面色差 ≤ 約 9（verify 門檻是 12，但 9 才是交付標準）。
- 頭髮 3×3×3 方塊；側面只看到半張臉，不畫側面眼睛。
- 格子高度由每張設計圖的臉部 texel 重估（1 voxel ≈ 臉部 1 texel ≈ 3.88 sheet px）。

## 主要位置

voxkit 和烘焙輔助腳本已在 repo（`tools/voxkit/`、`tools/bake/`）。voxkit 已在 2026-11-30 用 `thief`／`thief_sengoku` 實跑過；烘焙輔助腳本尚未從這個位置完整試跑。依賴與指令見各目錄的 `README.md`。

| 東西 | 路徑 |
|---|---|
| voxkit（建模工具） | `tools/voxkit/`。用專案的 Python 3，套件見 `tools/voxkit/README.md`（numpy、pillow、scipy；verify 可選 py-vox-io）。 |
| 角色設定 | `tools/voxkit/characters/<id>.py` |
| 設計圖（定稿，voxkit 預設讀這個） | `docs/concepts/elite-apose/NN_<id>_apose.jpg`。若要改用其他目錄，設 `VOXKIT_SHEET_ROOT`。 |
| 建模輸出／檢查圖 | `--out` 指定的工作目錄（例如 `out/<id>/`）。不要把試做輸出提交進 repo。 |
| 進度筆記 | 本地工作筆記可選；重要紀錄寫進 PR 描述。時間標 Europe/London。 |
| 烘焙輔助腳本 | `tools/bake/`（`gen_rigs.py`、`rig_overrides.json`、`lineup.py`、`preview.py`、`contact.py`、`sheet2.py`、`parts_all.sh`、`pr_body.example.md`）。路徑相對 repo 根目錄，也可用命令列或環境變數覆寫（見該目錄 README）。 |
| VOX 規範 | `docs/systemdesign/character-vox-spec.md` |
| rig 來源 | `godot/game/art/src/rig/<id>.vox`＋`<id>.rig.json`，說明 `rig/README.md` |
| 烘焙工具 | `tools/voxel_rig_bake.py` |
| Godot（本機安裝，不在 repo） | 設環境變數 `GODOT` 指向可執行檔。未設定時，`tools/_godot_headless.py` 會依序找 `/tmp/godot-setup/Godot_v4.7.2-stable_linux.x86_64` 和 PATH 裡的 `godot`。 |

## 開工前

1. 讀上一份進度筆記或相關 PR／issue，確認上一個代理停在哪。
2. `git fetch origin`，所有工作從 `origin/main` 開 worktree（見 `imdoing-char-git`）。
3. 記下目前所有角色 `.vox` 的 md5 做回歸基準。
4. 每次給 Jackson 的訊息：做了什麼、原因、沒動到什麼、數字（體素、色差）、回歸結果、PR 連結（未合併）、還差什麼、要他決定什麼。
