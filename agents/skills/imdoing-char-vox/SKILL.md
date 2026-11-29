---
name: imdoing-char-vox
description: >-
  用 voxkit 把 imdoing 的窄 A-pose 設計圖建成角色 VOX，並跑完整自檢
  （exposure、正面色差 ≤9、側面半臉／耳朵／後腦／頸後、回歸 cmp）。
  當設計圖已定稿、要新建或重修角色模型（精英、學生、主角、店員、客人、戰國 NPC）時使用；
  Jackson 退件後重修也用這份。交付前接 imdoing-char-review。
---

# 步驟 2：VOX 建模（voxkit）

**注意：** `voxkit` 與建模用的 Python 環境**不在本 repo**。目前只存在 Grok Bot 的 box 上：工具 `/workspace/imdoing-art/vox/voxkit/`，解譯器 `/workspace/imdoing-art/voxenv/bin/python`。沒有這份工具就無法在其他機器上跑本 skill 的指令；不要把 voxkit 加進 repo。

## 輸入／產出

- 輸入：`/workspace/imdoing-art/apose/NN_<id>_apose_narrow.jpg`（步驟 1 定稿）。
- 設定：`/workspace/imdoing-art/vox/voxkit/characters/<id>.py`（一個角色一個模組）。
- 產出目錄 `/workspace/imdoing-art/vox/<id>/`：`<id>.vox`、`<id>_front/back/left/right/three_quarter.png`、
  `<id>_comparison.png`、`<id>_face_compare.png`、`<id>_head_angles.png`、`<id>_stats.json`，加上各次修正的檢查圖。
- 規範全文：repo `docs/systemdesign/character-vox-spec.md`（以彌生 v4 為準）。

## 指令

```bash
cd /workspace/imdoing-art/vox
PY=/workspace/imdoing-art/voxenv/bin/python
$PY -m voxkit.build <id> --out /workspace/imdoing-art/vox/<id> --compose   # 建模＋渲染＋對照圖
$PY -m voxkit.verify <id> /workspace/imdoing-art/vox/<id>                  # 雙 parser、exposure、色差
```
試做時先 `--out /tmp/hd/<id>_try`，確定後才寫回正式目錄。一次一個角色一個 process（pipeline 是模組全域狀態）。

## 1. 寫角色設定（從最接近的角色複製）

人類 Q 版從 `student.py` 或 `alan.py` 開始；有尾巴／角從 `griffin.py`；矮小從 `nul.py`；長大衣從 `ran.py`；髮髻從 `kiko.py`／`yayoi.py`。

**先量設計圖，不要沿用別人的數字：**
- `S = 人物像素高度 / H`：髮頂到鞋底像素高。`H` 由臉部 texel 決定，讓 1 voxel ≈ 臉部 1 texel（≈3.88 px，彌生 3.883、學生 3.880）。
- `GRID = (W, D, H)` 三個都要是 3 的倍數（頭髮 3×3×3 方塊）。例：學生 60×48×117、Griffin 72×63×105、NUL 60×36×90、Ran 66×57×126。
- `FRONT/BACK/SIDE` 的 `cx`、`ground`、`front`：逐張量，不要抄。
- `HEAD_Z`、`TORSO_Z`、`FACE_ZR`、`FACE_X`、`CHEEK_BACK`、`EARS`、`SLEEVE` 依圖量。
- `FACE_MAP`／`SIDE_MAP`：從設計圖臉部逐格轉錄（眼、眉、嘴、腮紅），顏色放 `FACE_COL`（保留色，量化時不會被改）。
- `TITLE_ZH`、`COMPARE_CROPS`、`COMPARE_NOTE`：對照圖用的繁中標題和說明。

**角色 hook**（pipeline 會呼叫）：`classify`、`HULL_MASK`、`cuffs_hands`、`paint_body`、`props`、`flatten`、`late_props`、`post_sanitize`。

## 2. 建模規則（每個都是被退過件或彌生 v4 定下的）

| 規則 | 做法 |
|---|---|
| 頭髮 3×3×3 方塊 | `HAIR_K=3`，`HAIR_SNAP_Z0`／`HAIR_FINAL_Z0` 設在頭部起點 |
| 衣服平塗 | 布料用 `flatten()` 平色，不要把設計圖的光影烤進去 |
| 手工凸出物 | 蝴蝶結、胸章、掛繩、尾巴、角、急救箱、耳朵等用 `PROP_ZONE`／`SKIP_CLASSES` 從 hull 切掉，在 `props`／`late_props` 手工做 |
| 手臂深度 | 前臂和手的 y 深度夾在袖子深度內（`SLEEVE`），A-pose 手臂手工建 |
| 白色／淺色衣物 | 太接近灰底會從 hull 消失（學生的白襯衫、襪、鞋），要手工補成實心 z 帶 |
| 臉只在正面 | 眼、眉、嘴等特徵色只能出現在正面那層 |
| 側面半臉 | 側面看到頰、下巴；**不畫側面眼睛**。頭髮在側面是帽蓋，耳朵前面是臉頰（約頭深前 40–50%） |
| 耳朵 | 頭的中段深度、緊貼 `CHEEK_BACK` 後面、眼睛到嘴巴高度；凸出 1–2 voxel；設 `RESERVED` 免被 `sanitize_head` 洗掉 |
| 後腦 | 用設計圖 SIDE／BACK 量出的圓弧包絡（中段最鼓、頂部和頸後收），背面 X 寬度也收成橢圓；不要用平的 y 上限切 |
| 頸後顏色 | 頸後在衣領以上只能是頭髮或膚色，不能殘留襯衫白（學生 `_fix_nape_white`） |
| 腳 | 側面腳和小腿在軀幹中線正下方（NUL 修正） |
| 道具方向 | 跟設計圖多數視圖（BACK／SIDE／TOP）；FRONT 和其他視圖矛盾時要回報 |

## 3. 自檢清單（全部過才交）

1. `voxkit.verify` 結果 `RESULT: PASS`：
   - parsers OK（voxkit 和 py-vox-io 體素數相同）。
   - exposure：非正面每一面都是 0。
   - 正面色差 mean **≤ 9**（verify 門檻 12 只是底線；學生 9.2 是 Jackson 接受過的上限）。>40 的格子應只在髮緣反鋸齒。
2. 自己看每張渲染：`front/back/left/right/three_quarter`，必要時加 `three_quarter_back`。
3. 側面檢查：臉露出、無側眼、耳朵位置、頭髮和臉的比例、後腦圓、頸後無白、腳在中線。
4. 對照圖 `<id>_comparison.png`：設計圖和模型同視圖並排。
5. 統計寫下來：格子、體素數、表面數、顏色數、色差 mean／median／>40 格數。

## 4. 回歸（每次重建都做）

改 voxkit 共用檔（`pipeline.py`、`core.py` 等）或任何角色設定後，所有**其他**角色要位元組相同：

```bash
cd /workspace/imdoing-art/vox; PY=/workspace/imdoing-art/voxenv/bin/python
for c in yayoi alan sumi griffin nul ran mirror_you kiko student; do
  [ "$c" = "<id>" ] && continue
  $PY -m voxkit.build $c --out /tmp/reg/$c --norender >/dev/null &
done; wait
md5sum /tmp/reg/yayoi/yayoi_v4.vox     # 必須 392af0dffdd76debf521488fe677914f
for c in alan sumi griffin nul ran mirror_you kiko student; do
  cmp /tmp/reg/$c/$c.vox /workspace/imdoing-art/vox/$c/$c.vox && echo "$c identical"
done
```
基準以 repo 已收貨版本為準（`godot/game/art/src/rig/<id>.vox`、`art/src/player_alt3_remake.vox`）；目錄裡的檔若和 repo 不同，先比 repo。
已知 md5：Griffin `d620dc7b29ad1f90a089fedf0379233a`、NUL `db02fcc288546a9ec5ca738517c854ab`、學生重做 `6ea447d7a7888930b9042576e31e6fba`。
有任何一個不同 → 改動漏到共用路徑，用 `getattr(cfg, ..., 預設值)` 包起來讓舊角色走原路。

## 5. 檢查圖（Jackson 看的圖）

- 每次修正做一張專門的檢查圖，例如 `<id>_side_head_check.png`、`_back_head_check.png`、`_nape_check.png`、`_ear_check.png`、`_tail_check.png`、`_side_check.png`。腳本放 `/workspace/imdoing-art/vox/make_<id>_<what>_check.py`（參考 `make_student_nape_check.py`、`make_griffin_ear_check.py`）。
- 內容：設計圖同角度裁圖｜修正前｜修正後，必要時加 3/4 角度。
- 標籤**繁中＋英文**，字型 `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`，標題不可互相重疊。
- 顏色約定：紅框／紅線＝修正前或設計圖輪廓，綠框＝修正後。
- 比例：1 voxel = 6 render px（`px=6`，12 px 邊）；設計圖裁圖用 `y = ground − z·S` 換算，讓兩邊等高。
- 檔名和 repo 裡 `docs/concepts/elite-apose/NN_<id>_<what>_check.png` 對應。

## 6. 記錄

在 `/workspace/imdoing-art/vox/PROGRESS.md` 追加一段（時間標 Europe/London）：
原因、改了什麼（具體座標／參數）、統計、verify 結果、檢查圖路徑、回歸結果、PR／commit、什麼沒動。
然後進 `imdoing-char-review` 交付；VOX 進 PR 的方法見 `imdoing-char-git`。
