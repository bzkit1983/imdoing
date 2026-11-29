# 角色 VOX 製作規範（Character VOX Spec）— 草稿 v0.1

> 狀態：**草稿，待 Jackson 審閱**。尚未 commit 到任何 repo。
> 基準：彌生（Yayoi）v4（`/workspace/imdoing-art/vox/yayoi_v4.vox`，Jackson 評為「接近 BETA 美術」）。
> 本規範的每個數字都來自 v4 的實際建置腳本與設定；實作在 `/workspace/imdoing-art/vox/voxkit/`，
> `voxkit` 重現 v4 的結果**逐位元組相同**（見第 9 節）。
> 其餘七名角色（Alan／Sumi／Griffin／NUL／Ran／Mirror You／Kiko）的設計圖在 `/workspace/imdoing-art/apose/`，
> 本規範**尚未**對它們做過任何實測；第 10 節列出預期要補的地方。

---

概念設計圖（含正面預覽）見 [`docs/concepts/elite-apose/`](../concepts/elite-apose/README.md)。

## 0. 一句話流程

設計圖（FRONT／BACK／SIDE 三視圖，A pose）→ 量格線求比例 → 三視圖剪影相交成 visual hull →
顏色規則切出身體／道具／髮髻 → 手工轉錄臉部格子（FACE_MAP／SIDE_MAP）→ 影像取色（de-light 後 best-view sampling）→
頭髮 3×3×3 方塊化 → 臉部顏色保留進調色盤 → 驗證（雙 parser、exposure=0、對設計圖色差）→ 出圖。

---

## 1. 尺寸與比例（Target size & scale）

| 項目 | 規範值（Yayoi v4） | 說明 |
|---|---|---|
| 格子 Grid | **75 × 60 × 120**（x × y × z） | 三個維度都是 3 的倍數（頭髮方塊 3×3×3 要對齊） |
| 設計圖 | 1152 × 864 px，上排 FRONT／BACK／SIDE，下排 TOP | `apose/<n>_<name>_apose_narrow.jpg` |
| 人物高度 | 設計圖上 466 px（髮頂 y=27 → 地面 y=493；SIDE 地面 y=495） | 取髮頂到腳底（geta 底）的像素高度 |
| **1 voxel = 3.883 sheet px** | `S = 466 / 120` | **新角色同樣用 `S = 人物像素高度 / 120`**，不要改格子 |
| 設計圖方塊 | 髮方塊 ≈ 11.6 px（= 3 voxel）；布料方塊 ≈ 6.5 px（≈ 1.7 voxel，無法整數對應）；臉部 texel ≈ 3.9 px（= 1 voxel） | 用邊緣輪廓自相關量出；髮＝3 voxel 方塊，臉＝1 voxel 一格 |
| 設計圖校準（px） | FRONT：中心線 x=208.3、地面 493；BACK：中心線 x=580.5、地面 493；SIDE：前緣 x=863（= y 6）、地面 495 | 每個角色都要重量（`FRONT/BACK/SIDE` 三個 dict） |
| 中心線 | `CXV = 37.5`（voxel 37 居中）；鏡像欄 `CX = 37` | 對稱角色以此鏡像臉部地圖 |

**為什麼是 120？** 彌生 v1（48 高）、HD（80 高）都做不出設計圖的臉：眼睛 5×7 格、眉 1 格厚、嘴 1 格，
需要「臉部 1 texel = 1 voxel」才轉得出來。120 高＝設計圖臉部 texel 剛好 ≈ 1 voxel。
不要用比 75×60×120 更小的格子；更大的格子要重做整套數字（見第 8 節「次體素細節」）。

### 1.1 座標、朝向、檔案格式

- **MagicaVoxel**：右手系，**z 向上**。x 向右、y 為深度。
- **朝向**：角色**面向 −Y**，正面＝ y 最小的那一層（`y = 0` 一側）。相機在 −Y 看向 +Y 即為 FRONT。
- 從正面看，影像右側＝ +X ＝ 角色的**左**側。`az = 90°`（相機在 +X）看到角色**左側**（臉朝影像左，與設計圖 SIDE 同向）；`az = −90°` 為右側。
- 原點：格子索引 0 起算；腳底（geta 底）在 `z = 0`；實際佔用範圍（v4）x 7–67、y 4–53、z 0–119（手臂撐出 x 7 與 x 67）。
- 檔案：**MagicaVoxel `.vox` version 150**，chunk 結構 `MAIN > SIZE, XYZI, RGBA`（`voxkit/vox_io.py`）。
  - 單一 model，無 `nTRN/nGRP/nSHP` scene graph（MagicaVoxel 會自動包）。
  - **色盤索引 i（1..255）對應 `rgba[i-1]`**（符合官方規格）。注意：py-vox-io 的 `palette` 有 off-by-one 的函式庫習性，驗證時以 `read_vox`（本規範自有 parser）為準，py-vox-io 只比對體素數／尺寸。
  - 色盤索引 0 ＝ 空；RGBA 256 格全寫，沒用到的 alpha＝0。

### 1.2 身體比例（z 分區，Yayoi v4）

| z 範圍 | 部位 | 備註 |
|---|---|---|
| 0–6 | 木屐 geta | 木色 (104,70,43)；z ≤ 2 為齒（暗 (52,33,17)） |
| 7–15 | 足袋 tabi | 米白 (226,216,205)；帶子 (70,45,28) |
| 0–20 | 腿／袴（hakama）區 | `superellipse_round` 指數 3.0 |
| 20–75 | 軀幹（`TORSO_Z = (20, 75)`） | 指數 3.2；袖、手臂在此區 |
| 75–80 | 頸 | 臉圖最下列 z=81 的 `N` 為頸影（鏈到衣領） |
| 81–103 | 臉部盒（`FACE_ZR = (81, 103)`） | 臉圖範圍 z 81–106（含瀏海） |
| 75–119 | 頭（`HEAD_Z = 75`） | 頭高 45 voxel（約全身 37.5%）；髮頂 z=119 |
| 96.5（中心）| 髮髻 | 橢球（見第 5 節） |

頭身比約 **1 : 2.7**（頭 45／全身 120）。設計 brief 寫「頭約佔一半」是 chibi 風格目標；Yayoi 設計圖實測為上述比例，
**新角色以自己的設計圖量測為準，不要套 50%**。

### 1.3 A-pose 手臂

- 設計圖資料夾名為 `apose`（brief 文字寫 T-pose，實際圖為 A pose：手臂向外下方斜，約 35–40°（由袖口斜線 x 21→7、z 55→37 估算））。**以 `apose/` 的圖為準**。
- 袖子區：`|x + 0.5 − 37.5| ≥ 16.5`（即 x ≤ 21 與 x ≥ 54），袖的 y 深度 **16–35（20 格）**，袖外不得有其他深度（hull 外的 y 全部清掉）。
- 袖沿著斜線向外下延伸，最低端接**奶油色袖口（cuff）3 列**，再下為**膚色手**。
- 手：矩形，y 深度 **24–28（5 格）**，x/z 範圍取 FRONT 上膚色格的 10–90 百分位包圍盒（避免離群點）。
- 袖口之下不得有任何懸空體素（`cuffs_hands()` 會清掉）。

---

## 2. 調色盤（Palette）

### 2.1 規則

1. **≤ 255 色**（索引 1–255）。v4 剛好 255。
2. 取色：**不用設計圖原始像素**，而用 **de-lit 後的設計圖 `IMG_D`**：每個材質類別（class）各自把低頻亮度（高斯 σ = 14）除掉，
   比例夾在 0.7–1.45；保留方塊質感，但去掉整面的打光。
3. 材質類別（`classify()`，**Yayoi 的閾值，新角色必須重調**）：

| class | 材質 | Yayoi 判定 |
|---|---|---|
| 1 | 頭髮／深色 | `lum < 80` 且低彩度 |
| 2 | 袍／袴（靛藍） | `b > r+8` 且 `b ≥ g` |
| 3 | 腰帶紅 | `r−g > 38, g < 110, r > 80` |
| 4 | 膚色 | `r > 175, g > 115, r−b ≥ 45` |
| 5 | 奶油／白 | `lum > 165`、低彩度偏暖 |
| 6 | 木／棕 | 其餘中暗暖色 |
| 7 | 腮紅 | `r > 190, r−g > 58` |
| 8 | 其他 | — |

4. **最佳視角取色（best-view sampling）**：每個表面體素選「看得最正」的視圖（FRONT／BACK／+X 用 SIDE／−X 也用 SIDE）：
   佔用體積做高斯 σ = 2.0 取法線，分數 = 面向該視圖的法線分量（BACK ×0.97、−X ×0.9），分數 < 0.15 不取；
   取該格 0.8 S 視窗內「眾數類別」像素的中位數。看不到的內部體素用最近有色體素補。
5. **despeckle**：表面上孤立的 skin／cream／wood／blush／other 體素，若鄰域同類 ≤ 閾值（髮區 7、其餘 4）就改成鄰域多數類別；
   `PROTECT` 盒（臉部盒＋衣領 `x 24–51, y 0–18, z 60–80`）不處理。

### 2.2 保留色（reserved indices）— `quantise_reserved`

- 手工轉錄的臉部顏色**不進 median-cut**，而是精確寫進色盤最後的索引：
  v4 的 **16 個保留色在索引 240–255**，其餘 **239 色**由 PIL `MEDIANCUT`（`dither=NONE`）對所有非保留體素量化得出（索引 1–239）。
- 臉部碼（`FACE_COL`，**這是「渲染校準色」**：用 `calib` 讓軟渲染結果 ≈ 設計圖格中位數，所以數值比設計圖原色暗約 6%）：

| 碼 | 用途 | 色 (R,G,B) | 色盤索引 (v4) |
|---|---|---|---|
| `I` | 虹膜上半（深暖棕） | (43, 28, 19) | 240 |
| `L` | 上睫毛線 | (49, 32, 20) | 241 |
| `B` | 眉（62% 覆蓋，軟深棕） | (79, 57, 43) | 242 |
| `i` | 虹膜下半（較淺棕） | (82, 48, 32) | 243 |
| `g` | 睫毛下緣（57% 睫毛／43% 眼白） | (104, 90, 85) | 244 |
| `N` | 頸影 | (129, 87, 56) | 245 |
| `u` | 深陰影／混合邊緣 | (160, 124, 99) | 246 |
| `M` | 嘴 | (177, 133, 108) | 247 |
| `b` | 眉外端（半格） | (192, 141, 111) | 248 |
| `t` | 瀏海／臉緣陰影膚色 | (206, 165, 136) | 249 |
| `P` | 腮紅 | (214, 151, 132) | 250 |
| `p` | 腮紅邊（半格） | (220, 166, 142) | 251 |
| `s` | 膚色 | (222, 183, 154) | 252 |
| `W` | 眼白 | (227, 218, 214) | 253 |
| `H` | 高光（catch-light） | (229, 223, 217) | 254 |
| `c` | 下頷旁白領 | (255, 255, 255) | 255 |
| — | 髮外緣 `HAIR_C` | (40, 40, 42) | （進一般量化） |

> 索引順序由「排序後的 RGB 元組」決定，**不是設計意圖**。其他角色保留色的個數不同，索引也會不同；
> 規範要求的是：**保留色必須在 palette 內「精確存在」，且不會被 median-cut 吞掉**。

- 為何要校準：渲染器（和 MagicaVoxel 預設光）會讓正面格子變亮約 ×1.06，AO 會讓凹格變暗。
  `FACE_COL` 的做法：先放設計圖格中位數 → 渲染 → 量渲染格與目標差 → 乘上比例 → 重複一次，直到每類差 ≤ 1/255
  （v4：除 `c` 外每類 ≤ 1）。薄特徵（眉、高光、嘴、睫毛下緣）取「格面積平均色」而不是墨色，這樣才會像設計圖一樣細。

### 2.3 明暗色階（shading tone steps）

- **頭髮**：3 階平色 **44 / 48 / 52**（亮度，依方塊中位亮度對設計圖髮色的 12／92 百分位分成 3 檔），
  再乘設計圖髮色色偏 (0.989, 0.976, 1.035)。
- **方塊內明暗**（每個 3×3×3 方塊相同）：上緣一列 ×1.18、下緣一列 ×0.80、左緣（x 最小）一列 ×1.07、右緣一列 ×0.90。
  → 亮上／左緣、暗下／右緣。
- **抖動 jitter**：布料／木／袖口等 ±1.5–5%（以座標雜湊、鏡像對稱，確定性、不用亂數）。
- **不要**把陰影烘進顏色；陰影交給 MagicaVoxel／渲染器。

---

## 3. 臉部（Face）

> 優先級最高。**臉是「轉錄」出來的，不是用規則描述出來的。**

### 3.1 格子轉錄法（face_grid）

1. 設計圖 FRONT 臉部：以 `S = 3.883 px` 為格距、**中心線＝格子邊界 x=37.5、地面＝ z=0** 疊上體素格線。
2. 每格取像素中位數（`sheet_front_cells()`），再逐像素分類後**人工逐格確認**，寫成字串格（`FACE_MAP`：27 欄 × z 81–106）。
3. SIDE 臉部同理轉成 `SIDE_MAP`（y 8–15，z 82–98）。
4. 每次改動都輸出 **`<name>_<ver>_face_grid.png`**：設計圖裁切＋格線｜取樣格色｜手作地圖，左右對照可檢驗。
5. 再輸出 `<name>_<ver>_face_compare.png`（設計圖臉 vs 渲染臉，同比例）。迭代到肉眼難分。
6. 驗收指標：渲染的正面格與設計圖格的平均絕對色差 **≈ 9/255**（v4：mean 8.7–9.2、median 4.3、528 格中 14–18 格 > 40，都在髮緣／臉邊界）。

### 3.2 具體數字（Yayoi v4；單位 voxel，z 為列）

臉部盒：x 25–49（`CX ± 12`）；臉圖 x 24–50 共 27 欄，中心欄 x=37。**臉平面 y = 9**（`YF`）。

| 特徵 | 位置（左眼＝影像左；右眼鏡像） | 大小 / 色 |
|---|---|---|
| 眼 | 左 x 27–31、右 x 43–47；z 89–95 | **5 寬 × 7 高**（≈ 22.5 × 28.3 px，約臉寬 24%、臉高 34%） |
| 　睫毛 | z 95（x 27–31 全 `L`）；z 94 外側「睫毛尾」x 25–26 `L`，x 27–28 `g`（睫毛下緣半透），x 29–31 `L` | 上緣 1.6 列 |
| 　眼白 | 外側 2 欄：左 x 27–28、右 x 46–47；z 89–93 | `W` |
| 　虹膜 | 內側 3 欄：左 x 29–31、右 x 43–45；上 z 91–93 暗 `I`、下 z 89–90 淺 `i` | 3 × 5 |
| 　高光 | 1 格，左 x 31、右 x 43；z 93（虹膜內上角） | 設計圖只有 0.8 × 1.1 voxel，故取灰白 `H` |
| 　眼內緣 | x 32 / x 42：`t`／`u` 陰影格 | |
| 眉 | 左 x 27–31（外端 x 26 為 `b` 半格）、右 x 43–47；**z 98**，**1 格厚**、平直 | 色 `B` (79,57,43)；眼上緣 z95 與眉之間夾 z 96–97 兩列膚色 |
| 腮紅 | 左 x 25–28、右 x 46–49；z 86–88 | 4 寬 × 3 高（`P`），z 85 邊緣半格 `P`/`p` |
| 嘴 | x 36–38，**z 85**，1 高 × 3 寬 | `M` (177,133,108) |
| 眼距 | 兩眼內緣之間 x 32–42（11 格）；眼中心距離 ≈ 16 格 | 設計圖眼睛偏低、偏外 |
| 下巴／頸 | z 84：膚色 x 27–47；z 83：膚色 x 28–47（x 27 `t`、x 48 `u`）、白領 `c` x 25–26 / x 49；z 82：膚色 x 29–44、陰影 `u` x 45–46、白領 x 25–28 / x 47–49；z 81：`N` 頸影 x 31–44（14 欄）、白領 x 25–27 / 48–49 | 下頷膚色由 21 欄（z84）收窄到 16 欄（z82） |
| 瀏海 | 髮格 `k`：x 32–34、z 96–98 垂下的一縷（z 96 為尖端，眼眉之間）；左側額頭陰影窗 x 29–31、z 99–102（`t`）；中央額頭膚色空隙約 x 38–44，向上收窄到 x 42–43、z 105 | 逐格照設計圖，**不是對稱 V 形** |
| 瀏海前緣 | y = 7（z ≥ 99）、y = 8（z 94–98）；額頭膚色窗 y = 8 | 瀏海前出 1–2 格，眼不被壓 |

臉部不對稱（外緣睫毛尾、單側高光位置）照設計圖保留，不要為了好看而強制對稱。

### 3.3 側臉（profile）

- 臉條 y 9–15（7 格）顯示為膚色／陰影；側髮從 `y = CHEEK_BACK = 16` 起，所以側面看得到臉頰與耳。
- 耳：x 外側各 1 格、y 24–28、z 89–95；前緣一欄 `u`，上下緣 `t`，其餘 `s`。
- 下頷線 `JAW_Y = {82: 11, 83: 12, 84: 14, 85: 15}`：下頷在側面往後收（頸核心以 `N` 補）。
- **側面不畫任何眼、眉、腮紅（見 3.4）。**

### 3.4 正面專屬規則（front-only rule）— **強制**

> v3 的 bug：在側面板（x=25／49 外欄）畫了眼／眉／腮紅，MagicaVoxel 顯示所有外露面，所以「四雙眼睛」。

規則：

1. **特徵色（`FEATURE_CH = 'BbLgWIiHPpM'`）只能出現在臉平面最前一層體素（`y = YF`），最多再往後 1 格（`y ≤ YF+1`）。**
2. 從 +X／−X／+Z／−Z／+Y 任何一面看得到的體素，只能是**膚色或頭髮色**。
3. 包含：內部空腔暴露面、臉平面邊緣與側髮相接的稜、下頷底面。
4. 實作：
   - `SIDE_MAP` 只用 `s t u k`（膚／陰影／髮），不放特徵碼；
   - `sanitize_head()`：任何特徵色體素若有非 −Y 外露面或 `y > YF+1`，改成髮色（深墨色）或膚色（腮紅／嘴）／陰影膚色（眼白）；
   - 取樣到的、看起來像眼墨／眼白／腮紅的色（側面 sample 帶進來）也在 `side_zone` 內改掉；髮簪的木棕雜點也清成髮色。
5. 代價（已知、接受）：臉緣最外一欄的腮紅與睫毛尾變成膚／髮色（腮紅變 3 欄，睫毛尾變髮色）。

### 3.5 強制檢查 `exposure_report`（建置時 assert）

對**寫出後再讀回**的 `.vox`：

- 對每個特徵色體素，檢查它的 +X、−X、+Z、−Z、+Y 外露面；**每一面計數必須 = 0**。
- 另計 `deeper_than_YF+1`（特徵色比臉平面深 2 格以上）必須 = 0。
- `front_visible_features` 為資訊（v4 ＝ 110，不要求等於某值，但不得為 0）。
- v4 結果：`+X=0, −X=0, +Z=0, −Z=0, +Y=0, deeper_than_YF+1=0, front_visible_features=110`。
- 建置程式在非零時直接 `assert` 失敗，**不會寫成功訊息**。
- 另需人工看 head-angles 圖（0°/45°/90°/135°/180° 及 −45°/−90°/−135°）。

---

## 4. 頭髮（Hair）

1. **3×3×3 方塊規則**：設計圖髮方塊 11.6 px ＝ 3 voxel。髮區（z ≥ `HEAD_Z−6`＝69）以 3 為單位對齊格子原點（所以格子各維是 3 的倍數），
   一個 3×3×3 區塊只要髮體素 ≥ 50% 就整塊補滿，否則整塊清空（`snap_hair`，建 occ 之後再跑一次 `final_snap` 因為臉／下頷修改會打壞方塊）。
   排除：臉條（x `FACE_X ± 2`、y < 17、z 78–108）、髮簪盒（外擴 1）、髮髻橢球（外擴 2，保持圓形外輪廓）、非髮體素所佔的區塊。
2. **3 階平色＋亮上／左、暗下／右**：見 2.3。每方塊一個平色，方塊內再套邊緣明暗；髮外緣色 `HAIR_C` (40,40,42)。
3. 髮緣在**臉平面內的瀏海格**（`FACE_MAP` 的 `k`）**保留設計圖取樣色**，不套 3 階平色（v4 實測：套平色會讓正面色差 9.2 → 11.8）。
4. **髮髻（bun）**：橢球中心 (x 37.5, y 46, z 96.5)，半徑 (10.5, 9, 11.5)，`ymin = 40`；
   頭部 hull 在 y ≥ 40 且 z ≥ 75 處先挖掉，之後只用橢球補；上外緣一圈（`r > 0.62`、`z > cz−2`、最外 +y 層）加亮一階 (50,50,54) 讓髮髻從頭分離。
   沒有髮髻的角色：`BUN = None`。
5. **頭頂圓形**：`crown_round`：上半球 superellipsoid 指數 2.4、`cz = 92`、頂在 z = 119；`head_round`：頭部各 z 層前半（臉）指數 (2.8, 4.5) 近乎平面、後半 2.3 圓。
6. **髮簪**：x 24–61、y 45–46、z 103–104（穿過髮髻），色 (150,100,58)，頂列 ×0.82、尖端 ×0.85。
   設計圖 FRONT 與 BACK 髮簪方向互相矛盾（v4 取 FRONT）。
7. **瀏海體素**：見 3.2；`BANG_Y = ((99, 7), (94, 8))`。

---

## 5. 衣物、道具、足部、肢體粗細

| 項目 | 規範（Yayoi v4） |
|---|---|
| 身體 | FRONT 剪影 ∩ SIDE 剪影 → hull；每個 z 層以 superellipse 取代矩形（腿指數 3.0、軀幹 3.2）；再做 3D 高斯平滑 σ = 1.2，閾值 0.5（z < 5 木屐不平滑） |
| 前突物 | 軀幹 z 28–66、y ≤ 8 的 hull 前突全部丟掉，道具改手建（避免設計圖陰影被當成體積） |
| 腰帶蝴蝶結 | 取 BACK 紅色（class 3）遮罩：閉運算後，深度 = ceil(0.75 × 距邊緣 EDT)，上限 6，摺痕格 −1；y 36–41、z 38–62；**可以比 SIDE 剪影更厚**（讓蝴蝶結「鼓」） |
| 衣領 | 交疊奶油色細斜線；`PROTECT` 避免被 despeckle 吃掉；下頷旁白領塊 `c` 向後 7 格（避免漂浮板） |
| 袖口／手 | 見 1.3 |
| 腳 | 木屐 z 0–6，足袋 z 7–15；足袋上白色／膚色雜點要清掉，只留帶子 |
| 帳本 | x 18–30、z 39–56、3 格深（y 7–9）；封面邊框 (112,74,44)、書背陰影 (84,54,30)、內頁奶油 (236,222,196)、頁線 (196,178,150) 每 3 列；綁帶 z 45–46 (150,104,62) |
| 墨盒 | x 45–53、z 37–51；炭色 (62,63,66)／邊 (44,45,48)；棕帶 z 44–46 (132,92,52)；前方扣 |
| 毛筆 | 2×2 棒，z 40–62，x 由 49 斜到 47，y 4–5；筆桿 (184,140,92)，銅箍 z 57–58 (120,84,50)，筆尖 z ≥ 60 (28,24,22) |
| 肢體粗細 | 以 FRONT∩SIDE 剪影自然得出（袖深 20、手 5 深）；**設計規則：任何肢體最小斷面 ≥ 3 voxel，不留 1–2 voxel 的薄片或單格突出**（`cuffs_hands` 會清掉袖口下的細碎格） |

---

## 6. 建置流程（Pipeline）與程式結構

### 6.1 目錄（已實作，`/workspace/imdoing-art/vox/voxkit/`）

```
voxkit/
  vox_io.py          .vox v150 讀寫（read_vox / write_vox_indexed / grid_from_vox）
  core.py            設計圖載入＋classify＋de-light、view_maps、取樣、superellipse、quantise、軟渲染器(render)
  pipeline.py        v4 的共用管線（configure(cfg)；build；quantise_reserved；exposure_report；build_all）
  compose.py         face_compare / face_grid / head_angles / overview（繁中＋英文標籤，Noto Sans CJK）
  verify.py          驗收：雙 parser、exposure、色差、與參考 .vox 體素比對
  build.py           CLI：python -m voxkit.build <character> --out DIR [--norender] [--compose]
  characters/
    yayoi.py         彌生設定（常數＋手建 hook）
```

執行：`cd /workspace/imdoing-art/vox && ../voxenv/bin/python -m voxkit.build yayoi --out out/yayoi --compose`
（venv：numpy、pillow、scipy、py-vox-io）。單人物單行程（`configure(cfg)` 設定模組全域）。

### 6.2 設定 vs 共用程式

**放進角色設定檔（`characters/<name>.py`）：**

| 類別 | 欄位 |
|---|---|
| 識別／來源 | `NAME, VERSION, SHEET`（設計圖路徑） |
| 校準 | `S, GRID, CXV, CX, FRONT, BACK, SIDE`、`HEAD_Z, TORSO_Z` |
| 形狀規則 | `SLEEVE, BUN(None 可), PIN(None 可), BOW, PROP_ZONE, CROWN, SMOOTH, YF, CHEEK_BACK, FACE_HALF, FACE_ZR` |
| 臉 | `FACE_MAP, FACE_X0, SIDE_MAP, SIDE_Y0, FACE_COL, FEATURE_CH, HAIR_C, JAW_Y, NECK_HALF, BANG_Y, FOREHEAD_Z, NECK_OFF, COLLAR_DEPTH, CHIN_CLEAR_TOP, BANG_CLEAR_Y, EARS, SANITIZE, PROTECT` |
| 輸出 | `VIEWS, COMPARE, HEAD_CUT_Z, TITLE_ZH, SHEET_CROP` |
| Hook（需角色解剖） | `cuffs_hands(P, occ, Fc)`、`paint_body(P, occ, col, cls, cuff, hand, bow, bun)`、`props(P, occ, col)` |

**共用程式（`pipeline.py`／`core.py`）：** 剪影＋hull、superellipse／head／crown 圓化、臉平面幾何、best-view 取色＋despeckle、
`snap_hair`／`final_snap`／`hair_blocks`、`sanitize_head`、`quantise_reserved`、`exposure_report`、渲染、所有驗證圖。

**尚未一般化（誠實說明）：** `classify()` 的材質閾值、`cuffs_hands`（需要有 A-pose 袖）、`paint_body`（geta／tabi／髮髻亮緣）、`props`、
`build_occupancy()` 內部的 `Z−3`、`Z<5` 等少數魔法數字。換角色時這幾處多半要新寫 hook 或加設定。

### 6.3 階段

1. `view_maps()`：FRONT／BACK／SIDE 剪影＋類別在 voxel 格取樣（取格中央 0.8 S 視窗）。
2. `build_occupancy()`：hull → 丟前突 → 蝴蝶結／髮髻另算 → 圓化 → 高斯平滑 → crown。
3. `face_geometry()`：以 `FACE_MAP` 決定臉平面／瀏海前緣／頸／白領的 y，並以 `SIDE_MAP`、`JAW_Y` 做側臉。
4. `cuffs_hands()`（hook）。
5. `colour()` 兩次（第二次帶 `protect`）：取色＋despeckle；`snap_hair()` 中間插入。
6. `paint_face()` → `paint_body()`（hook）→ `props()`（hook）→ `ears()` → `neck_core()` → `final_snap()` → `hair_blocks()` → `sanitize_head()`。
7. `quantise_reserved()` → 寫 `.vox` → 讀回 assert → `exposure_report()` → 渲染。

### 6.4 驗證步驟（每次發版都要）

1. **兩個 parser**：自有 `read_vox` 與 py-vox-io `VoxParser` 讀同一檔，尺寸、體素數、色數一致（`verify.py`）。
2. **exposure check = 0**（3.5）。
3. **色差**：正面渲染 vs 設計圖臉部格，平均 ≈ 9/255（上限 12 視為失敗）。
4. **目視**：`face_compare`、`face_grid`、`head_angles`（0/45/90/135/180＋鏡像角度）、四面＋3/4 圖。
5. **（重構／改規範時）與前一版體素比對**：`python -m voxkit.verify yayoi OUT --ref yayoi_v4.vox` → `voxel-identical: YES`。
6. 不 commit（草稿期）；輸出放 `vox/` 或 `vox/out/<name>/`。

### 6.5 必出圖片

| 檔 | 內容 |
|---|---|
| `<name>_<ver>_{front,back,left,right,three_quarter}.png` | 軟渲染，`px = 6`（`ss = 2`），左＝`az 90`、右＝`az −90`、3/4＝`az −35, el 20` |
| `<name>_<ver>_head_angles.png` | 頭部特寫 0°/45°/90°/135°/180° 與 −45°/−90°/−135°（z ≥ 72），標籤繁中＋英文；**耗時約 4 分鐘** |
| `<name>_<ver>_face_compare.png` | 設計圖 FRONT／SIDE 臉部 vs 渲染，同比例 |
| `<name>_<ver>_face_grid.png` | 設計圖裁切＋格線｜取樣格色｜手作地圖（含 SIDE） |
| `<name>_<ver>_overview.png`（或 `X_vs_Y.png`） | 設計圖＋版本列；每列繁中＋英文標題、尺寸、體素數（總數＋表面）、色數；不得裁切 |

渲染器（`core.render`）：DDA ray cast、2× 超採樣、平滑頂點 AO、相對相機的軟 key light、軟影 0.68、曝光 ×1.15。
**同一個渲染器出所有圖，才能互相比較。** （渲染結果 ≠ MagicaVoxel 預設 viewport，僅作為版本內比較；最終 pixel 以 MagicaVoxel 目視確認。）

---

## 7. 已知限制與教訓（Known limits & lessons）

1. **次體素細節**：高光 0.8 × 1.1 voxel、眉厚 ≈ 1.1 voxel、嘴線 2 px ＝ 0.5 voxel。1 voxel = 3.9 px 的格子畫不出；
   現行折衷：薄特徵用面積平均色，高光放灰白單格。要更準就要約 2 px/voxel（模型高約 240，體素數約 ×8）。
2. **下巴後縮 vs 正面保真**：想讓下巴最前一列往後縮 1 格（讓側面下頷更像設計圖），渲染器 AO 會把那一列在正面壓暗約 29%，
   正面色差變大。v4 的折衷：正面下巴留在臉平面，只在**兩側**用 `JAW_Y` 收；側面下巴仍比設計圖前約 2 格。
3. **側面眼睛 bug（四雙眼睛）**：見 3.4。根因＝特徵色畫在可見側面板上，MagicaVoxel 顯示所有外露面。
   修正＝特徵色限正面一層＋`sanitize_head`＋`exposure_report` 強制為 0。**教訓：任何手畫顏色都要檢查「外露面」而不是只看正面渲染。**
4. **髮外緣硬塞 hair-lock 體素（試過）**：想用髮塊蓋住臉緣腮紅側面，側面看起來像暗點。放棄，改把外緣腮紅／睫毛尾改色。
5. **髮瀏海平色化**會讓正面色差變差 → 臉平面內瀏海格保留取樣色。
6. **渲染器 AO 偏差**：凹進一格的臉列會暗；所有臉色需做「渲染校準」（2.2）。
7. **讀圖快取**：同名圖片被讀過後可能是舊的；比對時用新檔名；合成圖用 JPEG 存檔再讀。
8. **設計圖資訊會互相矛盾**（髮簪方向）：選 FRONT 為準，並在報告裡寫明。
9. **設計圖視角是偏差的**：FRONT 偏中心線 208.3 而非畫面中心；每個角色都要實測中心線與地面（FRONT／BACK／SIDE 各一組）。
10. **py-vox-io 調色盤 off-by-one**：只拿來比對體素數，不用它驗顏色。
11. 側面（SIDE）設計圖有眼、眉、腮紅的剖面，但**本規範選擇不重現**（避免再出現多眼）；如要重現必須是「臉平面最前一層、只在最外欄、1 voxel 寬」，且仍通過 exposure=0（目前定義下無法通過，故不做）。

---

## 8. 新角色檢查清單（Checklist）

1. [ ] 取得 `apose/<n>_<name>_apose_narrow.jpg`；確認 FRONT／BACK／SIDE 三視圖與 A pose。
2. [ ] 量：人物像素高度（`S = H_px / 120`）、FRONT／BACK 中心線 x、地面 y、SIDE 前緣 x 與地面 y；髮方塊與布料方塊像素（自相關）。
3. [ ] 新建 `characters/<name>.py`（複製 `yayoi.py`），填校準、`GRID = (75, 60, 120)`。
4. [ ] 重調 `classify()` 閾值（髮色、衣色、膚色、特殊材質：Griffin 鱗片、NUL 機體金屬等需要新類別）。
5. [ ] 決定頭／軀幹／腿 z 分區、袖／手參數；無髮髻／髮簪就設 `BUN=None`／`PIN=None`。
6. [ ] **轉錄臉**：疊格線 → 取樣 → 人工確認 → `FACE_MAP`／`SIDE_MAP`；先出 `face_grid.png` 給人看。
7. [ ] 臉色校準（渲染 → 比對 → 乘係數 → 重複），目標每類 ≤ 1/255、薄特徵用面積平均色。
8. [ ] 寫 `cuffs_hands`／`paint_body`／`props` hook（或把共通的東西提升進 pipeline）。
9. [ ] 建置 → `exposure = 0`、雙 parser、色差 ≈ 9/255。
10. [ ] 出齊第 6.5 節圖片；在 MagicaVoxel 實際開啟，目視前／側／後／頂各面**沒有多餘的眼、眉、腮紅**。
11. [ ] 寫「與設計圖差異清單」（誠實，不誇大），交 Jackson 審。
12. [ ] 未經 Jackson 同意不 commit。

### 8.1 各角色預期要新增的東西（尚未驗證）

| 角色 | 預期特殊處理 |
|---|---|
| Alan／Sumi／Ran／Kiko／Mirror You | 與彌生同類人形：改 classify 顏色、臉圖、服裝 hook |
| Griffin | 鱗片局部、尾巴（z-up 外突，類似蝴蝶結的 BACK 凸出規則）；新增材質類別 |
| NUL | 機體：臉可能非膚色，`FEATURE_CH` 與 `sanitize_head` 的「改回膚色」要換成機體面板色 |

---

## 9. voxkit 重構結果與現況

- 實作位置：`/workspace/imdoing-art/vox/voxkit/`（見 6.1）；v1／HD／v3／v4 的原腳本保留不動（`build_yayoi*.py`）。
- **重現性驗證**（已做）：
  - `python -m voxkit.build yayoi --out /tmp/hd/vk2 --compose` 產生的 `yayoi_v4.vox` 與 `/workspace/imdoing-art/vox/yayoi_v4.vox`
    **逐位元組相同（`cmp` 無差異、md5 `392af0dffdd76debf521488fe677914f`）**；
  - 五張渲染圖（front／back／left／right／three_quarter）與 `head_angles.png` 與原檔**逐像素相同**；
  - `verify.py --ref yayoi_v4.vox`：兩個 parser OK、exposure 全 0、色差 mean 8.7/255（median 4.3）、voxel-identical YES。
- 重構為**機械式抽取**：行為一致優先，沒有改演算法。`configure(cfg)` 以模組全域承載設定（單角色單行程）。
- 未被練習的路徑：`BUN = None`、`PIN = None`、`BOW` 為空、`classify()` 以外材質；這些守衛已加但沒有第二個角色可驗。
- 渲染（`--compose`）慢：`head_angles` 約 4 分鐘；日常迭代可用 `--norender`。

---

## 10. 已定案（Jackson，2026-11-29）

1. **格子高度**：不固定 120。每個新角色依設計圖的臉部 texel 大小重新估算高度（臉格大的角色可以低於 120）。
2. **色差目標**：正面色差 ≈ 9/255 已足夠；遇到問題再個別調整，不另做瀏海逐格轉錄。
3. **側臉五官**：不重現設計圖 SIDE 的眼睛／腮紅；側面只用膚色、耳朵和頭髮（見 7.11、第 3 節 exposure 規則）。
4. **一般化**：`classify()`、`cuffs_hands` 等不預先一般化，按每個角色再分析和調整。
5. **存放位置**：本規範放進 repo，檔名 `character-vox-spec.md`（`docs/systemdesign/`）。
