---
name: imdoing-char-bake
description: >-
  用 tools/voxel_rig_bake.py 把已收貨、已有 rig.json 的 imdoing 角色全解析烘焙成遊戲精靈
  （13 動作 × 16 向＋16 靜態），共用 disp 0.542。當要 bake／焙烘／重烘角色、加新 rig 角色進遊戲、
  或檢查烘焙結果（裁邊、身高、回歸）時使用。絕不用舊的區域平移腳本處理高解析模型。
---

# 步驟 5：烘焙

烘焙程式是 `tools/voxel_rig_bake.py`。對照用的 `lineup.py`、`preview.py`、`contact.py`、`sheet2.py`、`parts_all.sh` 和 PR 描述範本在 `tools/bake/`（見該目錄 README）。路徑相對這次 worktree 的 repo 根目錄，也可用 `--sprites`／`--out` 或 `SPRITES_DIR`／`BAKE_OUT` 覆寫。這些輔助腳本尚未從 repo 這個位置完整試跑；第一次實際跑會用下一個新角色來驗證。

## 原則（Jackson 已定）

- 用 `tools/voxel_rig_bake.py` 全解析分件烘焙（1 voxel = 1 貼圖像素，遊戲用 anchors 的 `disp` 縮放）。
- **不可**用舊的 `voxel_character_anims.py` 區域平移姿勢處理高解析模型，會把外形弄壞。
- 全部共用 `disp` **0.542**（彌生的倍率，約 120 高 ≈ 65px）。保留相對身高：NUL 矮（約 49px 站高）、Ran 高（約 68px）。**不逐一拉到同高，不做全遊戲重新縮放。**
- 先烘焙已收貨的角色，再做剩下的 VOX（Jackson 指定的次序）。
- 要取代現役角色時，先用新 id 烘焙預覽（`player_alt3_remake`），現役 id 不動。

## 準備

```bash
git fetch origin
git worktree add /path/to/wt-<topic> -b art/rig-bake-<topic> origin/main
cd /path/to/wt-<topic>
md5sum godot/game/art/sprites/*.png godot/game/art/sprites/*.import > /tmp/baseline_sprites.md5
cp godot/game/art/sprites/anchors.json /tmp/anchors_before.json
cp godot/game/art/sprites/anim_manifest.json /tmp/manifest_before.json
```
（此 bot 不碰有未提交改動的 `/workspace/imdoing` 主 clone，只在那裡 `git fetch`／`git worktree add`。基準檔放 `/tmp/` 或這次工作目錄即可。）

1. 把 `.vox` 和 `rig.json` 放進 `godot/game/art/src/rig/`（步驟 4）。
2. 新 id 加進 `voxel_rig_bake.py` 的 `RIG_IDS`。
3. 若 `art/src/<id>.vox` 本身也在 src 根目錄（如 `player_alt3_remake`），`voxel_sprites.py` 會因為有 `rig/<id>.rig.json` 而跳過它，不會被一般烘焙覆蓋靜態圖——確認仍是如此。

## 烘焙

```bash
python3 tools/voxel_rig_bake.py <id> [<id2> ...] --jobs 8          # 完整：13 動作 × 16 向 + 16 靜態
python3 tools/voxel_rig_bake.py <id> --only idle,walk --jobs 8     # 快速試看
```
- **同一時間只跑一個烘焙 process**：每次都會寫同一份 `anchors.json` 和 `anim_manifest.json`，並行會互相覆蓋。多個角色放在同一條指令裡依序做。
- 每個角色輸出 41 幀 × 16 向 = 656 幀＋16 靜態（`<id>_<k>.png`、`<id>_<anim>_<facing>_<frame>.png`）。
- 13 個動作：idle、walk、run、dash、clean、fight、checkout、slip、down、restock、walk_carry、cast、deliver（精英崗位要的都在裡面）。
- 輸出出現 `WARNING ... touches the fixed canvas edge` → 有幀被裁到。先查 rig（跌倒時伸出的部件），真的需要才加大 `CANVAS_R`／`CANVAS_TOP`（見 `imdoing-char-rig`）。最終烘焙不可有 WARNING。

## Godot 匯入

```bash
# 先設 GODOT 指向本機 Godot 4.7.2（未設時 tools/_godot_headless.py 會再試常見路徑）
$GODOT --headless --path godot/game --import
git status --short
```
- 新 PNG 會產生 `.import`，要一起 commit。
- 匯入可能順手改到**無關**的 `.import`／`.uid`（版本欄位、其他資源）。只保留新角色相關的，其餘還原：`git checkout -- <path>`；不該有的新 `.uid` 用 `git clean` 只清那幾個檔。

## 檢查

1. **回歸**：`md5sum -c /tmp/baseline_sprites.md5 --quiet` 不可有 FAILED；舊角色（`player*`、`clerk_*`、`customer*`、`thief*`、`player_yayoi`）位元組相同。
2. `anchors.json`／`anim_manifest.json`：只有新增 key，舊 key 值不變（用 Python 載入兩份比對）。新 key 帶 `"disp": 0.542`，`sources[id] = "rig_vox"`。
3. 動作表：每個角色做一張 idle／walk／checkout／walk_carry／restock／fight／clean × 面向 0／4／8／12，自己逐張看：
   ```bash
   python3 tools/bake/contact.py <id> out/bake/contact_<id>.png
   python3 tools/bake/preview.py <id> anim idle,walk,fight --out out/bake
   ```
   - 手臂揮動時袖子跟著（不留在原地）、尾巴沒被腿帶走、道具沒被拆開、跌倒沒被裁邊、朝向正確。
4. 身高對照（正面、斜前方），和彌生、現役學生、一般店員並排：
   ```bash
   python3 tools/bake/lineup.py 0 out/bake/lineup_k0.png
   python3 tools/bake/lineup.py 2 out/bake/lineup_k2.png
   ```
5. Godot 實機：用遊戲的 `Vox` 載入器擺一排截圖（上排 idle、下排崗位動作），確認 disp 縮放後顯示正常。
6. 測試：`python3 tools/test_character_anims.py`（新 id 先加進 `REQUIRED`，見 `imdoing-char-apply`）、`python3 tools/run_ci_static.py`。

## 身高參考（disp 0.542，站高 / 正面精靈高）

彌生 65 / 73.7、Alan 63.4 / 72.1、Sumi 60.2 / 66.1、Griffin 56.9（含角）/ 63.4、NUL 48.8 / 56.9、Ran 68.3 / 76.4、Mirror You 58.5 / 64.0、Kiko 60.2 / 77.0（髮髻）、學生重做 63.4 / 71.0。現役學生 69、一般店員 72。
「正面精靈高」是斜俯視下腳到最高點，比站高多一點；跟 Jackson 講數字時要說清楚是哪一種。
寬度也會變：學生重做格子 90→60，換掉現役後會變瘦（約 45px → 33px 寬），要事先告訴他。

## 臉部貼花（issue #200）

可選。每個角色一個資料夾 `godot/game/art/src/face_decals/<id>/`（3 到 5 張小圖 + `decals.json`），格式見該目錄 README 和 `tools/bake/face_decals.py`。
`voxel_rig_bake.py` 烘焙時依朝向疊上去，並跟著頭部錨點走。沒有貼花資料夾的角色，輸出必須與加這層之前逐 byte 相同（可用 `--no-decals` 做對照）。VOX 本體不改。試做角色是 `thief_remake` 和 `thief_sengoku_remake`。

## 已知限制（交付時要說）

- Sumi：闊袖在 A-pose 貼身，擺手時身上留一條細白袖邊。
- Ran：長大衣下擺跟著兩條腿分開擺。

## 產出與交付

- 檢查圖放 `docs/concepts/elite-apose/bake_lineup.png`、`bake_lineup_k2.png`、`bake_godot_lineup.png`、`bake_<id>_anims.png`；中間工作檔放 `--out`／`BAKE_OUT` 指定的目錄，不要把試做輸出提交進 repo。
- 和 `imdoing-char-apply` 的改動放同一個 PR（#184 的做法），標「請勿合併，待審」，PR 描述可參考 `tools/bake/pr_body.example.md`（佔位符範本，開新 PR 時換成這一次的數字與連結）：身高表、動作、各角色備註、改動、檢查。
