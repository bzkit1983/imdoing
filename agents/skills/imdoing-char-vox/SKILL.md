---
name: imdoing-char-vox
description: >-
  用 voxkit 把 imdoing 的窄 A-pose 設計圖建成角色 VOX，並跑完整自檢
  （exposure、正面色差 ≤9、側面半臉／耳朵／後腦／頸後、回歸 cmp）。
  當設計圖已定稿、要新建或重修角色模型（精英、學生、主角、店員、客人、戰國 NPC）時使用；
  Jackson 退件後重修也用這份。交付前接 imdoing-char-review。
---

# 步驟 2：VOX 建模（voxkit）

voxkit 在 repo 的 `tools/voxkit/`，角色設定在 `tools/voxkit/characters/<id>.py`。依賴與指令見 `tools/voxkit/README.md`。2026-11-30 用 `thief`／`thief_sengoku` 第一次實跑過（修正見 PR「小偷／戰國小偷 VOX」）。

## 輸入／產出

- 輸入：`docs/concepts/elite-apose/NN_<id>_apose.jpg`（步驟 1 定稿；voxkit 預設讀這裡，可用 `VOXKIT_SHEET_ROOT` 覆寫）。
- 設定：`tools/voxkit/characters/<id>.py`（一個角色一個模組）。
- 產出目錄由 `--out` 指定（例如 `out/<id>/`）：`<id>.vox`（彌生為 `yayoi_v4.vox`）、`<id>_front/back/left/right/three_quarter.png`、
  `<id>_comparison.png`、`<id>_face_compare.png`、`<id>_head_angles.png`、`<id>_stats.json`，加上各次修正的檢查圖。不要把試做輸出提交進 repo。
- 規範全文：`docs/systemdesign/character-vox-spec.md`（以彌生 v4 為準）。

## 指令

在 repo 根目錄（或這次工作用的 worktree 根目錄）執行：

```bash
python3 tools/voxkit/build.py <id> --out out/<id> --compose   # 建模＋渲染＋對照圖
python3 tools/voxkit/verify.py <id> out/<id>                 # 雙 parser、exposure、色差
```

- `verify` 的色差讀 `out/<id>/<id>_front.png`。用 `--norender` 快速迭代後，要再跑一次有渲染的 build 才 verify，否則量的是舊圖。
- `--compose` 裡 `head_angles` 最慢（約 2–3 分鐘）；迭代時先不加 `--compose`，定稿再跑一次。

也可 `PYTHONPATH=tools python3 -m voxkit.build ...`。試做時先把 `--out` 指到臨時目錄，確定後才寫到要提交的位置。一次一個角色一個 process（pipeline 是模組全域狀態）。

## 1. 寫角色設定（從最接近的角色複製）

人類 Q 版從 `student.py` 或 `alan.py` 開始；有尾巴／角從 `griffin.py`；矮小從 `clerk_nul.py`；長大衣從 `ran.py`；髮髻從 `kiko.py`／`yayoi.py`。

**先量設計圖，不要沿用別人的數字：**
- `S = 人物像素高度 / H`：髮頂到鞋底像素高。`H` 由臉部 texel 決定，讓 1 voxel ≈ 臉部 1 texel（≈3.88 px，彌生 3.883、學生 3.880）。
- `GRID = (W, D, H)` 三個都要是 3 的倍數（頭髮 3×3×3 方塊）。例：學生 60×48×117、Griffin 72×63×105、NUL 60×36×90、Ran 66×57×126。
- `FRONT/BACK/SIDE` 的 `cx`、`ground`、`front`：逐張量，不要抄。
- `HEAD_Z`、`TORSO_Z`、`FACE_ZR`、`FACE_X`、`CHEEK_BACK`、`EARS`、`SLEEVE` 依圖量。
- `FACE_MAP`／`SIDE_MAP`：從設計圖臉部逐格轉錄（眼、眉、嘴、腮紅），顏色放 `FACE_COL`（保留色，量化時不會被改）。
- `TITLE_ZH`、`COMPARE_CROPS`、`COMPARE_NOTE`：對照圖用的繁中標題和說明。`COMPARE_CROPS = {'front'|'back'|'left': (x0, y0, x1, y1)}` 是設計圖像素框，`--compose` 用它產生 `<id>_comparison.png`。

**實跑學到的（thief／thief_sengoku）：**
- 臉的 `sheet_front_cells` 對照：`'k'` 格（取樣頭髮）最貼設計圖。混色格（髮緣、眼角、口罩上緣）用 `'k'` 讓它取設計圖該格的中位色，比硬選一個保留色好。`late_props` 裡逐格取樣見 `thief.py` 的 `sample_hair_cells`。
- 凸出臉面的頭髮格（`BANG_Y`）會讓下面的額頭膚色吃 AO，正面變暗 20–30%。能平就平；要凸就把下面一列膚色調亮一階。
- `sanitize_head` 的 `side_zone` 會把側面露出的「偏棕、偏暗」非保留色改成 `HAIR_C`；取樣的眉毛／髮束格若凸出臉面也會被洗掉。這種角色把 `side_zone` 的 y 上限設很小（例：`(74, 103, 6)`）。
- 頭巾／帽兜不是頭髮，但 class 1 會被當頭髮切成 3×3×3 並套 `hair_blocks` 的亮頂暗底條紋。布料改在 `late_props` 用自己的方塊色（`hood_tones`）。
- 設計圖頭部若和臉中心差半格，3×3×3 方塊（以 `MIRROR_SUM` 對稱）會一邊吃掉一邊長出，頭歪一格。在 `HULL_MASK` 把頭部的 FRONT 遮罩對臉中心鏡像取交集（`thief_sengoku.py`）。
- `final_snap` 不碰臉帶（到 `FACE_ZR[1]+9`），頭巾在臉上方會留一格一格的階梯；需要時在 `late_props` 自己補 3×3×3（`snap_wrap_top`）。
- `pipeline.py` 還有兩個彌生的固定高度：`hair_blocks` 的臉面保護從 z 81 起、`final_snap` 的臉帶從 z 78 起。臉比彌生低的角色，這兩個高度以下的瀏海／臉旁頭髮會被重切或重上色；目前角色都不受影響，改成讀設定前要做回歸。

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

## 2b. sheetnpc 角色精修（新主角 player_remake 學到的，修戰國主角時照做）

`tools/voxkit/sheetnpc.py` 的選項全部預設關閉，只在角色設定開；其他角色輸出逐 byte 不變（改完要驗）。新主角的做法與數字見 `characters/player_remake.py`。

1. **側面頭部用設計圖 SIDE 上色**：`HEAD_SIDE = dict(nmin=0.3, hair=True, skin=[(y0, y1, z0, z1)])`。頭部朝 ±X 的表面體素取 SIDE 格子（鬢角、耳、鬍渣、髮型都對得上），`skin` 盒子只蓋側面眼睛（側眼留給烘焙貼花）。正面看得到的那一層（臉框內）保留 FRONT 顏色，否則正面色差會升。側面色差（自做量測：頭部側面體素 vs SIDE 格子）24 → 約 10–12。
2. **臉板做成平側壁**：`FACE_FILL_Y = 26`（臉板一直填到耳朵前）。圓角頭的臉側每一欄都會同時被正面和側面看到，側面就出現橫條紋；平側壁讓側面那片只屬於側面。
3. **耳朵挖空**：`HULL_YMIN = [(x0, x1, z0, z1, ymin)]` 把 FRONT 耳朵那幾欄在耳朵深度（SIDE 的 y）之前挖掉；正面仍看到耳朵，側面看到臉頰。
4. **臉邊的鬢角不是五官**：`FEAT_NOT` 蓋住臉框兩側的深色鬢角欄，不然它們會被當五官、又因側面外露被改成膚色（正面色差 11.5 → 10.0 的主要來源之一）。
5. **下巴墊一行**：`CHIN_LEDGE = True`，最下一行臉的輪廓色不會因為底面外露被改成膚色（限 FRONT 輪廓內）。
6. **淺色衣服去顆粒**：`LIGHT_MERGE = dict(lmin=130, smax=40, k=2)`（只動頭以下的淺色、低彩度體素：小 k-means + 3×3×3 多數決）＋ `COL_MED = 5`、`DESPECKLE = 6`。剩下的條紋多半是圓角階梯的光影，不是顏色。
7. **頭髮上的灰白點**：`HAIR_SPECKS = 108`（頭頂以上或耳後的灰白低彩度體素改成最近的髮色）。
8. **身體圓一點**：`ROUND_P = (2.8, 2.5, 2.6)`（腿、身體較圓；頭維持 2.6，改到 2.2 會切掉臉框角，正面色差 +5）。
9. 每次只改一項、只重建這一個角色看 `verify` 正面色差＋側面字元圖（SIDE 格子 vs 模型側面）；確定後才烘焙一次。
10. 烘焙側臉貼花（#200／#201 的做法；#206 追蹤後續優化）：先 `--only idle --no-decals` 烘一次取色和找臉位置，再用 `tools/bake/make_pilot_face_decals.py` 這類產生器寫 `godot/game/art/src/face_decals/<id>/`。k=4 臉朝畫面右、k=12 朝左（k=2 是右 3/4），側眼「瞳孔在前、眼白在後」；只貼 k=3、4、12、13（5、11 偏背面不貼）；`ox/oy` 從 10 倍放大的 idle 幀讀（眼睛在瀏海下第一行膚色）。新主角 `player_remake` 與四個客人重做後來已拿掉側眼，不要再為他們產生貼花；小偷重做仍用這套做法。
11. **淺米色衣服要把 LIGHT_MERGE 放寬**：預設 `lmin=130, smax=40` 對偏米、偏褐的和服可能一個體素都抓不到。客人平民用 `lmin=110, smax=60` 衣服才會變平。官方正面色差只量臉框，衣服好不好要看圖。
12. **FEAT_NOT 一定要看暴露檢查**：框如果蓋到真正的五官，五官色會漏到側面，建模會直接失敗（平民試過就這樣）。普通客人和武士用臉邊的頭髮欄就沒問題。
13. **正面兩側如果是髮綹，不要用 HULL_YMIN**：那是前面的頭髮，挖空會把頭髮挖掉。只有 FRONT 上明顯是耳朵、而且 SIDE 顯示耳朵在更後面時才挖。
14. **ERASE 只能蓋道具本身**：hull = FRONT ∩ SIDE，SIDE 擦太大就會把下半身、衣襬或垂下的手從輪廓挖掉。商人舊的算盤 SIDE 盒子 (870,309)–(960,399) 連衣襬、袴和手臂都擦掉，再手工填一個 y=3–24 的實心盒子，側面就變成一片棕色牆，下半身像消失了一樣。武士 SIDE 劍是 `((x0,y0,x1,y1), width)` 粗線段（不是矩形）；寬度 44 把劍前面的手一起擦掉，側面就出現背景的白塊，手和身體像被挖走。修正：ERASE 緊貼道具；側面圖上道具從手後面穿過時，把線段在手的位置拆開，手留在 SIDE 取樣裡。手工道具不要畫成貫穿身體深度的實心盒子，也不要蓋過已有的手。
15. **眼睛白色常被聚成陰影色**：FEAT 分群可能把眼白（高亮、接近膚色）併進 K 這類泥棕，或乾脆漏掉（不成五官）。平民左眼幾乎沒有眼白、右眼白也不滿高，就是這樣。對照設計圖逐格把眼白改回 `B`、把深色眼廓改回 `C`（只改 FEAT_CELLS，不要為了更亮的白新增接近頭帶／衣服的特徵色，否則暴露檢查會中招）。官方正面色差會跟著下降（11.3 → 9.9）。


## 3. 自檢清單（全部過才交）

1. `voxkit.verify` 結果 `RESULT: PASS`：
   - parsers OK（voxkit 和 py-vox-io 體素數相同）。
   - exposure：非正面每一面都是 0。
   - 正面色差 mean **≤ 9**（verify 門檻 12 只是底線；學生 9.2 是 Jackson 接受過的上限）。>40 的格子應只在髮緣反鋸齒。
2. 自己看每張渲染：`front/back/left/right/three_quarter`，必要時加 `three_quarter_back`。
3. 側面檢查：臉露出、無側眼、耳朵位置、頭髮和臉的比例、後腦圓、頸後無白、腳在中線。
4. 對照圖 `<id>_comparison.png`：設計圖和模型同視圖並排（`--compose` 產生，需要 `COMPARE_CROPS`）。
5. 統計寫下來：格子、體素數、表面數、顏色數、色差 mean／median／>40 格數。

## 4. 回歸（每次重建都做）

改 voxkit 共用檔（`pipeline.py`、`core.py` 等）或任何角色設定後，所有**其他**角色要位元組相同。
基準是**改動前**用同一份 voxkit（origin/main）重建的輸出，不是 repo 裡的收貨檔：

```bash
CHARS="yayoi alan sumi griffin nul ran mirror_you kiko student clerk_base"   # 加上其他已有設定的角色，去掉 <id>
# 1) 改動前（乾淨的 origin/main worktree）先做基準
for c in $CHARS; do python3 tools/voxkit/build.py $c --out /tmp/reg-base/$c --norender >/dev/null; done
# 2) 改動後重建
for c in $CHARS; do python3 tools/voxkit/build.py $c --out /tmp/reg/$c --norender >/dev/null; done
# 3) 比對（彌生輸出檔名是 yayoi_v4.vox；其餘是 <id>.vox）
for c in $CHARS; do for f in /tmp/reg-base/$c/*.vox; do
  cmp -s "$f" /tmp/reg/$c/$(basename "$f") && echo "$c identical" || echo "$c DIFF"
done; done
```

為什麼不直接比 repo 檔：2026-11-30 實測，從 origin/main 重建時 alan、sumi、griffin、nul、ran、mirror_you、kiko 和
`godot/game/art/src/rig/<id>.vox` 位元組相同，clerk_base 和收貨 md5 相同；但
- `rig/player_yayoi.vox` 是 Y 軸鏡像存的（翻 y 後才完全相同），直接 `cmp` 一定不同；
- 學生和 `player_alt3_remake.vox`（md5 `6ea447d7a7888930b9042576e31e6fba`）差 171 個體素、每個 ≤4 RGB（numpy／scipy 版本造成的量化漂移）。
所以 repo 檔只用來確認「基準本身沒歪」，回歸判定一律用步驟 1 的基準。
有任何一個不同 → 改動漏到共用路徑，用 `getattr(cfg, ..., 預設值)` 包起來讓舊角色走原路。

## 5. 檢查圖（Jackson 看的圖）

- 每次修正做一張專門的檢查圖，例如 `<id>_side_head_check.png`、`_back_head_check.png`、`_nape_check.png`、`_ear_check.png`、`_tail_check.png`、`_side_check.png`。一次性檢查腳本放在工作目錄即可；若值得留給之後的角色，再放進 `tools/voxkit/` 並在 PR 說明。
- 內容：設計圖同角度裁圖｜修正前｜修正後，必要時加 3/4 角度。
- 標籤**繁中＋英文**，字型 `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`，標題不可互相重疊。
- 顏色約定：紅框／紅線＝修正前或設計圖輪廓，綠框＝修正後。
- 比例：1 voxel = 6 render px（`px=6`，12 px 邊）；設計圖裁圖用 `y = ground − z·S` 換算，讓兩邊等高。
- 檔名和 repo 裡 `docs/concepts/elite-apose/NN_<id>_<what>_check.png` 對應。

## 6. 記錄

在 PR 描述（以及可選的本地進度筆記）追加一段（時間標 Europe/London）：
原因、改了什麼（具體座標／參數）、統計、verify 結果、檢查圖路徑、回歸結果、PR／commit、什麼沒動。
然後進 `imdoing-char-review` 交付；VOX 進 PR 的方法見 `imdoing-char-git`。
