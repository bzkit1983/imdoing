---
name: imdoing-char-design-sheet
description: >-
  為 imdoing 生成新的角色設計圖（Chibi＋Voxel 轉面圖，FRONT／BACK／SIDE＋TOP，1152×864，窄 A-pose）。
  當要為新角色概念、精英、NPC、主題外觀、隱藏角色／頭目、沒有設計圖的舊角色重做，或任何要先出圖
  才走 VOX（imdoing-char-*）或 GLB（imdoing-glb-pipeline）的角色時使用。涵蓋 brief、GenerateImage
  prompt 範本、兩段式生成、編輯修圖與交付。版面規格、一致性清單和放進 repo 的細節以 imdoing-char-sheet 為準。
  關鍵字：角色設計圖、轉面圖、turnaround、design sheet、Chibi Voxel、窄 A-pose、GenerateImage、精英、隱藏角色、頭目。
---

# 生成角色設計圖（新角色從無到有）

這份是從七位精英＋彌生（2026-11-28）、主角、一般店員、普通客人、安土桃山武士／平民／商人、
主角戰國外觀（2026-11-29）、小偷／戰國小偷（2026-11-29）實際出圖的做法整理的。
**版面規格、一致性清單、修圖和放進 repo 的步驟寫在 `imdoing-char-sheet`，這份不重複，只補「怎樣從文字生成一張合格的新圖」。**
Jackson 自己給了圖（T-pose、草圖、舊圖）時，走 `imdoing-char-sheet` 的「做法 A：只改姿勢」，不要重新發明造型。

## 何時用

- 新角色、新 NPC、新主題外觀，沒有任何設計圖。
- 遊戲裡只有舊的低解析小模型（如舊 `thief`），要以新品質重新設計。不要直接從舊小模型建模。
- 精英、隱藏角色、頭目等，在建 VOX 或交 GLB 前先要一張定稿轉面圖。
- 麻煩客人**不另出圖**（測試版用該主題客人模型改色，見 `docs/systemdesign/elitecustomer.md`）。

## 品質目標

- 彌生 Yayoi 是目標品質：`docs/concepts/elite-apose/2_yayoi_apose.jpg`（VOX v4 據此建成）。
- 和 `docs/concepts/elite-apose/` 現有 0–17 號同一模板、同一世界觀：Chibi＋Voxel，MagicaVoxel／Minecraft 式硬邊方塊，
  不是光滑黏土公仔。非玩家角色對齊 `player_alt3`（學生）的 Q 版；客人、小偷、店員靠**服裝剪影**分開，不只靠改色
  （`docs/systemdesign/art-interim-v1.5.md`）。

## 一、收集輸入（先寫 brief，不要直接生圖）

1. 讀 repo 文件找官方設定：角色目錄、locale、`docs/systemdesign/*`、`story/themes/*`、`docs/concepts/elite-apose/npc_design_notes.md`。
   官方通常**沒有寫外觀**；推想的部分要在 brief 標成「假設」，並在交付時告訴 Jackson。
2. 若遊戲裡已有舊模型或舊精靈：截出舊外觀（如 `old_thief_montage.png`），**保留身分特徵**（小偷：兜帽、黑面罩、深酒紅上衣、淺灰褲；
   戰國小偷：整身靛藍包頭），讓新圖一看就是同一角色。
3. 和現有角色區分：列出最接近的 2–3 個角色，寫明髮型、主色、道具哪裡不同（主角 vs 阿蘭 vs 墨的寫法見 `npc_design_notes.md`）。
4. 每個角色寫一份 brief：身分（年齡、性別若未定就寫 gender-neutral）、髮型、表情、服裝逐件＋色碼、道具在**哪隻手／哪一側**、
   每個視圖要看到什麼、設計理由、假設。
5. 一般 NPC 用「簡單群眾款」：細節比英雄角色少、極小尺寸也讀得出剪影、平塗色塊。要改色的部位（如客人外套）用**單一平色**。
6. 不畫真實品牌、logo、血腥、可讀文字（主角的「非官許」字樣這類，之後烘焙時另加）。

## 二、參考圖（GenerateImage 的 `reference_image_paths`）

| 情況 | 第一張 | 第二張 |
|---|---|---|
| 一般新角色（兩段式第 2 段） | 第 1 段的初稿（定外觀和窄臂姿勢） | 版面／比例範本，例如 `docs/concepts/elite-apose/1_alan_apose.jpg` 或 `3_sumi_apose.jpg` |
| 重做有舊模型的角色（一步到位） | 版面範本（同主題的定稿，如戰國角色用戰國圖） | 舊遊戲精靈截圖（只取身分，不取解析度） |
| 修上一版 | 風格範本 | 上一版的生成圖（加「STRICT FIXES vs the SECOND image」） |

prompt 裡一定要寫清楚每張參考圖的用途，並加「Do not copy the first image's character, clothes, hair or colours」。
`aspect_ratio` 用 `4:3`，生成後 resize 到 **1152×864**。

## 三、prompt 範本（英文，實際用過）

完整例子：本機工作目錄（此 bot 為 `/workspace/imdoing-art/`）的 `prompt_a5_*`、`prompt_a6_*`、`npc/prompt_a6_thief.txt`、
`npc/prompt_a6_clerk.txt`、`npc/prompt_a6b_protagonist_sengoku.txt`。結構固定四段：

**第 1 段：版面＋比例＋姿勢（照抄，不要自己改寫）**

```
Create a new character in the exact sheet layout, rendering style, chibi proportions and narrow arm pose of the FIRST attached image (a chibi voxel turnaround sheet): oversized head about 2.5 heads tall total, short stubby body, blocky Minecraft-like voxel cubes, soft studio render, light grey background with thin horizontal guide lines, exactly THREE views in the top row (FRONT, BACK, SIDE) with labels underneath, and exactly ONE true top-down TOP view (looking straight down at the head, arms as short blocks right beside the torso) centered below with the label TOP. Exactly four views, no duplicate views, no grid boxes. RELAXED NARROW A-POSE in every view: arms hanging close to the body at about 20 degrees, hands just beside the thighs with a small gap of air, no T-pose. Feet planted directly under the torso, standing straight, not stepping forward. Do not copy the first image's character, clothes, hair or colours.
```

沒有參考圖的第 1 段初稿（`prompt_a5_*`）改用：

```
Chibi voxel character turnaround sheet (FRONT, BACK, SIDE top row, TOP below, light grey background with guide lines), blocky Minecraft-like voxel cubes, big head small body, soft studio render, with a RELAXED NARROW A-POSE: arms hanging down close to the body at only about 20 degrees from the torso, hands just beside the thighs with a small gap of air between arm and body (no touching), palms facing inward. No T-pose, no horizontal or wide arms in ANY view, including TOP (from above, arms appear as short blocks right beside the torso).
```

**第 2 段：角色身分＋頭＋表情**

`Character: <身分一句>. <髮色＋髮型，voxel hair>; <帽／頭巾>. <表情：two small dark dot eyes, tiny <mouth>, pink blush>.`

**第 3 段：服裝逐件＋色碼＋道具位置**

`Outfit: <上衣 (#RRGGBB) 與領／袖細節>; <下身>; <鞋>. <道具：在 LEFT/RIGHT hip / hand / back，哪個視圖看到>. Nothing in the hands / no weapon / no lettering, no logos, no crest（視角色）.`

**第 4 段：四面一致＋逐視圖清單＋文字限制**

```
Colors must match in all four views: <逐項列主色>. FRONT shows <...>. BACK shows <...> (rounded back of head and nape, no shirt colour at the nape). SIDE shows only half of the face, NO second eye; <...>; feet directly under the body. TOP shows <頭頂形狀>, square shoulders, short arm blocks beside the torso. Only the four labels FRONT, BACK, SIDE, TOP; no other text.
```
一般 NPC 再加：`Simple crowd-NPC design: fewer details than a hero character, a clear readable silhouette at tiny size, flat clean colour blocks.`

## 四、生成流程

1. **第 1 段初稿（a5）**：用純文字窄臂 prompt 生成，定外觀。存 `<id>_draft.jpg`。
2. **第 2 段定版（a6 hybrid）**：參考圖＝初稿＋版面範本，prompt 開頭改成
   `Redraw the character from the FIRST attached image, keeping its exact character design, outfit, colors and its narrow arm pose ..., but in the exact sheet layout and chibi proportions of the SECOND attached image ... Do not copy the second image's character, clothes, hair or colours.`，其餘三段不變。
   （過往 NPC 全部用這個做法：`prompt_a5_*` 定外觀，`prompt_a6_*` 以墨 Sumi 的窄 A-pose 圖定版面。）
3. 有舊模型的角色可一步到位：第一張版面範本、第二張舊精靈（見 `npc/prompt_a6_thief.txt`）。
4. 可以生多張候選再挑最符合清單的一張（主角就有 `protagonist_narrow_draft_a/b`）；落選或舊版保留成 `_v1`、`_v2`、`_draft_a/b`，不要覆蓋唯一的舊圖。
5. 把用過的 prompt 存成檔（`prompt_<round>_<id>.txt`；編輯步驟寫進 `edit_prompts_r<N>.txt`），方便下一個代理重做。

## 五、自檢（交出前逐項看，放大四個視圖並排）

先跑 `imdoing-char-sheet` 的〈一致性檢查〉全部項目，再加以下生成時特有的檢查：

- [ ] 剛好四個視圖、四個標籤，沒有重複視圖、格子框、豎虛線、多餘文字或 logo。
- [ ] 每個視圖（包括 TOP）都是窄 A-pose；TOP 的手臂是貼身短塊，不是橫臂。TOP 是真的從頭頂往下看。
- [ ] 方塊感足夠：頭髮、兜帽、手指都是硬邊方塊；不是光滑黏土（主角戰國第一版、小偷第一版都因此重做）。
- [ ] 顏色接近 brief 色碼和舊模型主色（戰國小偷第一版偏紫藍 #2C2849，和舊靛藍差太多，被改掉）。
- [ ] 沒有畫錯符號（主角戰國第一版畫出類似三葉葵的圈紋，改成無圈雙葉芽）。
- [ ] TOP 的頭頂顏色正確（小偷第二版 TOP 誤畫成棕髮，應是兜帽黑）。
- [ ] SIDE 只見半張臉、不畫第二隻眼；腳在軀幹正下方。SIDE 在現有圖都是臉朝畫面左（看到角色**左側**），判斷道具左右時以此為準。
- [ ] 道具左右四面一致（婚戒只在左手、刀在左腰、背物位置），FRONT 和 BACK／SIDE／TOP 矛盾時以多數視圖為準並記錄。

## 六、常見失敗與修法（Jackson 的修正與過往紀錄）

| 問題 | 原因 | 修法 |
|---|---|---|
| T-pose 或寬 A-pose（約 45°） | 早期共用 prompt 寫 T-pose／45°；範本手臂寬 | 用上面窄臂原文；寬臂版（`protagonist_apose_narrow_v2_widearms.jpg`）已淘汰 |
| 頭約佔一半身高的超 Q 比例 | 舊 brief 寫「head about half」 | 寫「about 2.5 heads tall total」；建模時仍以實際設計圖量測為準 |
| 光滑公仔感 | 沒強調方塊 | 編輯模式加「hard-edged blocky Minecraft-like voxel cubes ... NOT a smooth clay or rounded figurine look」 |
| 婚戒／打價槍／算盤／刀在不同視圖換邊 | 生成模型不理解左右 | 先局部修（下段），寫清楚「on the LEFT hand only (viewer's right in FRONT)」；修不好就在 `npc_design_notes.md` 誠實記錄，建模以多數視圖為準 |
| BACK 多畫刀柄、背物在 BACK 換肩 | 同上 | 用背景色塗掉多餘部件，或整格鏡像 BACK（人物左右對稱時）（2026-11-30 戰國圖修正） |
| 顏色偏離舊模型 | 色碼被忽略 | 編輯模式只改色，寫明新色碼（`#2A5E8E`／`#17395A`） |
| 一張圖修第二次又出新錯 | 重生整張 | 優先局部改；重生時把上一版當第二張參考，寫「STRICT FIXES vs the SECOND attached image: (1)… (2)…」逐條列，並寫「Keep ... as in the SECOND image」 |

**局部修圖**（不重生整張）：GenerateImage 編輯模式只改出錯部分（參考圖＝上一版＋風格範本，prompt 寫「make X ..., keep everything else」）；
或用 PIL 鏡像、塗背景色、只重上某區顏色（保留方塊明暗）。改完重跑第五節。

## 七、交付與放進 repo

照 `imdoing-char-sheet` 的〈放進 repo〉與 `imdoing-char-git` 的「docs 直推 main」：

1. 編號：`docs/concepts/elite-apose/README.md` 表格的下一個號（目前 0–17 已用）。檔名 `NN_<id>_apose.jpg`，`<id>` 盡量用遊戲 id。
2. 做正面預覽 `previews/NN_<id>_front.jpg`；更新 README 表格，需要時重做 `previews/preview_*.jpg`。
3. 在 `npc_design_notes.md` 加一節：對應文件、延續舊模型的什麼、設計、剪影、和誰區分、一致性（誠實列問題）、修圖紀錄、prompt 檔位置。
4. 從 `origin/main` 開新 worktree，commit（中文訊息，如「新增小偷與戰國小偷窄 A-pose 設計圖」），`git push origin HEAD:main`。
   push 被拒就 fetch 後只 rebase 這個未推的 commit；**永不 force-push**；**不碰有未提交改動的主 clone**（此 bot 是 `/workspace/imdoing`）。
   設計圖可直推 main（Jackson 2026-11-29 准許，t55u），但仍要給他看。
5. 給 Jackson（繁體中文）：新圖（重做角色附舊 vs 新並排）、設計理由、假設、仍有的不一致、commit 連結。圖有錯先改圖，他點頭或叫你建模後才往下走。

## 八、交棒

- 體素路線：`imdoing-char-pipeline` → `imdoing-char-vox`（voxkit 預設讀 `docs/concepts/elite-apose/NN_<id>_apose.jpg`）。
- GLB 路線：Jackson 提供 GLB 時走 `imdoing-glb-pipeline`；收件時要對照設計圖，道具不符（例如球棒數量）先問，不要擅自改。
- 側臉：VOX 的側臉怎樣處理以 `docs/systemdesign/character-vox-spec.md` 現行版本為準（側臉貼花 #200 曾試做，部分角色之後又拿掉重烘）；設計圖 SIDE 一律保持乾淨、只有半張臉。

## 非人形／特殊設計

同一模板也用過在非人形物件和頭目概念（本機 `hidden-child-designs/yummy_cat_truck_sheet.jpg`、`fantasy_boss_sheet.jpg`，1152×864，
FRONT／BACK／SIDE＋TOP、同樣淺灰底和標籤，未進 repo）。車輛等非人形沒有姿勢要求，但四面造型、顏色、標誌位置仍要一致。
`fantasy_boss_sheet.jpg` 手臂外張，不是窄 A-pose；若要拿來建模，先照 `imdoing-char-sheet` 做法 A 改成窄 A-pose 並請 Jackson 確認。
