# NPC／外觀設計圖說明（窄 A-pose 轉面圖，GB-18）

模板與八位精英、主角相同：Chibi＋Voxel，上排 FRONT／BACK／SIDE，下方 TOP，淺灰底，窄 A-pose（手臂約 20°）。
Prompt 在 `/workspace/imdoing-art/npc/`：`prompt_a5_*`（純文字窄姿勢初稿）、`prompt_a6_*`（hybrid，以初稿定外觀、以墨的窄 A-pose 圖定版面）、`*_draft.jpg` 為初稿。
文件依據：`origin/main` 的 `docs/systemdesign/{clerksystem,eliteclerk,customer,appearance,art-interim-v1.5}.md`、`story/themes/theme-historic.md`。這些文件**沒有寫任何一般店員／客人的具體造型**，只有以下約束，其餘為設計提案。

共通約束（來自文件）：
- 非玩家角色對齊 `player_alt3` 的 Q 版；客人、小偷、收銀員、補貨員靠**服裝剪影**分開，不只靠改色（art-interim-v1.5）。
- `customer_hurry`／`customer_slow` 沿用客人網格只換衣色 → 客人衣服用單一平色，方便改色。
- 一般店員有四崗位 `cashier／restock／security／cleaner`，目前模型靠帽色／衣色分（藍帽收銀、綠補貨、深色保安、黃帽清潔）。
- 一般客人在安桃山主題進行中隨機抽武士／平民／商人；急／慢只改行速，不另 bake。

## 9 一般店員 `9_clerk_apose_narrow.jpg`
- **對應：** `clerksystem.md` 一般雇員（無名、非精英）。
- **設計：** 鈷藍（約 `#2F5FB8`）短袖 polo 制服＋白領＋袖口白條；鈷藍棒球帽（正面白色小塊）；左胸空白白名牌；淺卡其長褲；白運動鞋。栗棕短髮，微笑。手上無道具、無圍裙。
- **崗位處理：** 這是**基礎款**（沿用現有收銀＝藍色）。補貨／保安／清潔建議之後只換帽色＋胸前小圖示（綠／深灰／黃），網格不變。
- **區分：** 阿蘭是青綠背心＋海軍藍褲；主角是赤陶圍裙；此款無圍裙、無背心、整身鈷藍。
- **一致性：** 四面一致；帽舌在 SIDE 清楚，BACK 看到帽後扣，TOP 看到帽頂鈕。窄 A-pose 成立。

## 10 普通客人 `10_customer_apose_narrow.jpg`
- **對應：** `customer.md` 一般客人（C137 現代都市路人）。文件沒有造型，故沿用現有客人精靈的色彩（紫外套＋橘領）做延續。
- **設計：** 單一平色梅紫（約 `#6B4A8C`）拉鏈外套＋橘（`#E07A2F`）內領；炭灰長褲；白運動鞋；栗棕及肩直髮、中性表情。無包、無帽、無配件，最泛用。
- **改色：** 外套為單色，方便急／慢客人換衣色。
- **一致性：** 四面一致。SIDE 看到外套側面與頭髮長度；髮長比 prompt 的「中長」更長（接近背中），與紀子、墨有些接近，但衣色和無配件可分。窄 A-pose 成立。

## 11 武士客人 `11_sengoku_samurai_apose_narrow.jpg`（`customer_sengoku_samurai`）
- **對應：** `theme-historic.md` §外觀，一般客人三外觀之一；brainstorm 提到「武士催促」。
- **設計：** 黑髮髮髻（chonmage）、表情嚴肅；炭黑和服袖＋淺灰綠（約 `#9CAA9A`）肩衣（kataginu，尖肩翼）與全長袴；深棕腰帶；二刀（長刀＋脇差）黑漆鞘置於**左腰**，保持入鞘；白足袋＋木屐。無甲、無血、無家紋。
- **剪影：** 方正尖肩翼＋後斜雙刀，是三款裡最易辨的。與彌生（靛藍小袖、低髻、短袴）分開。
- **一致性問題（誠實）：** 刀在 FRONT 在角色左腰（正確）；BACK 的刀尖出現在畫面左側（角色右側）、刀柄在畫面右側，有點交叉；SIDE（右側視）本應被身體擋住左腰的刀，卻畫成明顯在身前可見。窄 A-pose 成立。

## 12 平民客人 `12_sengoku_civilian_apose_narrow.jpg`（`customer_sengoku_civilian`）
- **對應：** 同上，平民。
- **設計：** 未染麻米色（約 `#C9B791`）短和服＋棕腰帶；及膝泥棕短褲、膝上一塊補丁；白色手拭巾（tenugui）頭帶；深棕後腦小髻；草鞋、赤腳。中性、無武器、無背物。
- **剪影：** 最低調、最矮的簡樸款；頭帶是主要識別。
- **一致性：** 四面一致（補丁在 FRONT 與 SIDE 都看得到）。TOP 視圖手臂比其他視圖稍寬地露在肩外，但仍是貼身短塊，不是 T-pose。窄 A-pose 成立。

## 13 商人客人 `13_sengoku_merchant_apose_narrow.jpg`（`customer_sengoku_merchant`）
- **對應：** 同上，商人；與「官許專賣／特許狀」主題呼應，是三款裡最「做生意」的一款。
- **設計：** 森綠（約 `#2F6B4A`）羽織＋淡金格紋滾邊，米色內衣、深棕腰帶、中棕短褲、白足袋＋木屐；背上大米色風呂敷包袱；腰間木算盤；圓臉微笑、整齊小髮髻。
- **剪影：** 背上的大包袱在 BACK／SIDE／TOP 都最顯眼。
- **一致性問題（誠實）：** 算盤在 prompt 指定為右腰，但 FRONT 畫在角色左腰（畫面右側），SIDE（右側視）卻又看得到，位置前後不一。包袱、羽織、色彩四面一致。窄 A-pose 成立。

## 14 主角戰國外觀 `14_protagonist_sengoku_apose_narrow.jpg`（`player_sengoku`）
- **對應：** `theme-historic.md`／`appearance.md`：`player_sengoku`＝半纏／短袴，tint＝藩色（文件說明「設計定稿／未 bake」）。brainstorm：短袴＋半纏、頭巾可染藩色。
- **身份延續：** 同一張臉、深棕微捲亂髮、疲憊善眼、鬍渣、金婚戒（戒指見下方問題）。
- **tint 基底：** 半纏取**中性淺暖灰／生成色**（約 `#D9D3C3`，深炭灰領緣袖邊），短袴 `#CFC8B6`，頭帶近白。乘上藩色後仍能保持亮度與色相；炭灰領緣與草鞋、棕髮、膚色建議**不吃 tint**（只對半纏／袴／頭帶套 tint）。
- **配件：** 白手拭巾頭帶（髮仍露出）；背上圓徽換成手縫的雙葉小芽（無圓框、無文字；背面是「非官許」字樣的預留位，字之後在 bake 時加）；白足袋＋草鞋；背後是無鋒的原木棒（白布纏握把，作改造的店內防身工具），非血腥。
- **一致性問題（誠實）：**
  - 窄 A-pose 四面成立；棒在 BACK 與 SIDE 都在背後。
  - 婚戒又落在 SIDE 的可見右手（應只在左手）；FRONT 看不到戒指。這和第一版主角的問題相同，之後 bake 時要以左手為準。
  - 身體的方塊感比主角原稿略弱（手指和袖子稍平滑），第一次嘗試（`14_protagonist_sengoku_apose_narrow_v1.jpg`）更光滑且畫了類似三葉葵的圈紋，所以改用第二次（雙葉芽、無圈）。
  - 頭帶結打在後腦，BACK、SIDE、TOP 三面一致。

## 15 學生 `15_student_apose.jpg`（`player_alt3`）
- **對應：** `appearance.md` 的 Look 造型 `player_alt3`（學生）。現役仍是舊 90×40×130 的 `godot/game/art/src/player_alt3.vox`。
- **重做 VOX（待審）：** `godot/game/art/src/player_alt3_remake.vox`（60×48×117，66,638 體素）。曝光檢查通過（非正面特徵色為 0）。正面色差 mean 9.2/255、median 8.0（verify 門檻 12；目標 9，殘差主要來自設計圖髮緣抗鋸齒）。已依設計圖修正側面臉與耳朵，並把後腦／後頸改成圓弧（頭髮向後鼓出再收進衣領上方的短後頸，不再是垂直髮牆）。其後修正頸後白帶：髮沿與紅領之間的襯衫色體素改為膚色後頸／頭髮（體素數仍為 66,638）。對照圖：[15_student_comparison.png](15_student_comparison.png)、[15_student_face_compare.png](15_student_face_compare.png)、[15_student_side_head_check.png](15_student_side_head_check.png)、[15_student_back_head_check.png](15_student_back_head_check.png)、[15_student_nape_check.png](15_student_nape_check.png)。尚未替換現役來源，亦未 bake。
- **來源：** Jackson 提供的 T-pose 轉面圖（FRONT／BACK／SIDE／TOP，手臂平舉）。只改姿勢：手臂降到約 20° 窄 A-pose，其餘外觀保持原設計，沒有重新發明造型。
- **設計：** 黑色凌亂方塊髮（大顆 3×3 立方體、不規則輪廓）；淺膚色；簡單臉（小點眼、淺頰紅、極小的嘴；SIDE 為乾淨側臉，沒有側眼）。白短袖襯衫、紅領、胸前紅蝴蝶結／領結、紅袖口；橙紅證件掛繩，胸前彩色識別證（綠／橙／黃條紋，有小字 PASS）；海軍藍短褲；偏高的白襪與白色運動鞋。
- **一致性：** FRONT／BACK／SIDE／TOP 的頭髮、服裝與掛繩一致。TOP 手臂改為貼在頭／肩兩側的短塊（白袖＋紅袖口＋膚色手），不再是 T-pose 的長橫臂。
- **轉換說明（誠實）：** 頭、髮、臉與識別證取自 Jackson 原圖（對齊後貼上 A-pose 身體）；手臂與窄 A-pose 身體來自依原圖生成的姿勢轉換。SIDE 保持原圖的乾淨側臉（無側眼）。TOP 頭髮是原圖的大顆方塊髮，短臂是後來對齊貼上的，接縫處有輕微鋸齒。
