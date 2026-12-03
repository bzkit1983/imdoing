---
name: imdoing-char-sheet
description: >-
  imdoing 角色設計圖收件與修訂。當 Jackson 給一張角色圖（T-pose、草圖、舊圖）、
  要為沒圖的角色出設計圖、或設計圖各視圖互相矛盾（道具在不同手、尾巴方向不同、
  刀／算盤／戒指畫錯）時使用。產出 1152×864 窄 A-pose 轉面圖（FRONT／BACK／SIDE＋TOP），
  檢查一致性後直接放進 main。建模前一定先過這步。
---

# 步驟 1：設計圖收件、改窄 A-pose、修圖

## 輸入

- Jackson 給的圖（聊天附件；子代理讀不到私人附件時，先由主代理複製到本機工作目錄）。
- 或文字描述（沒圖的角色）＋ `docs/concepts/elite-apose/npc_design_notes.md` 的設定。
- 版面範本：`docs/concepts/elite-apose/1_alan_apose.jpg`（窄 A-pose 版面）。

## 產出

| 檔案 | 位置 |
|---|---|
| 定稿（voxkit 預設讀這個） | `docs/concepts/elite-apose/NN_<id>_apose.jpg` |
| 正面預覽 | `docs/concepts/elite-apose/previews/NN_<id>_front.jpg` |
| 本機工作稿／舊版 | 可留在工作目錄（例如 `NN_<id>_apose_narrow_v1.jpg`），不必進 repo；若要讓 voxkit 讀工作稿，設 `VOXKIT_SHEET_ROOT`。 |
| 生圖 prompt | 本機工作檔即可（留檔方便重做）。 |

`NN` 用 README 表格的下一個編號（目前 0–17 已用）。`<id>` 盡量用遊戲 id（如 `player_sengoku`、`customer_sengoku_samurai`）。

## 版面規格（所有角色一致）

- 1152 × 864 px，淺灰背景，有細的水平參考線。
- 上排 FRONT／BACK／SIDE，標籤在下方；下排正中 TOP（真正從頭頂往下看）。
- Q 版比例，約 2.5 頭身，大頭短身。
- **窄 A-pose**：手臂貼近身體約 20°，手在大腿旁。不要 T-pose，也不要寬 A-pose（寬臂版 `protagonist_apose_narrow_v2_widearms.jpg` 被淘汰過）。
- SIDE：只看到半張臉，**不畫側面眼睛**；耳朵在頭的中段深度，介於眼睛和嘴巴高度之間。
- 所有視圖顏色、髮型、道具一致。

## 做法 A：從 Jackson 的圖改姿勢（學生的做法）

Jackson 說「先將此變成 A pose 再設計和生成」時：
1. **只改姿勢**。髮型、臉、衣服、掛繩、胸章、顏色、比例一律保留。
2. 用 GenerateImage，附兩張參考：他的原圖（設計）＋ `docs/concepts/elite-apose/1_alan_apose.jpg`（版面／手臂角度）。
   prompt 要寫明「保留第一張的所有外觀，只把手臂放到約 20°，版面照第二張」。
3. 生成後若頭、臉、胸章走樣：把原圖的頭／髮／臉／胸章**貼回去**（PIL 合成），只用生成圖的手臂和身體姿勢。
4. resize 到 1152×864。

## 做法 B：從文字出新圖（精英、NPC、沒圖角色）

prompt 結構照 `prompt_a6_alan.txt`：
- 第一段：沿用第一張參考的手臂姿勢＋第二張的版面，Q 版比例、灰底、參考線、標籤、真 TOP。
- 第二段：角色身分、髮型、表情（小點眼、小嘴）。
- 第三段：服裝逐件寫，含色碼（如 `#2AA8A0`）、道具在哪隻手、哪個視圖看得到。
- 最後一段：**Colors must match in all four views**，並逐個視圖列出要看到什麼。
沒有設計圖的角色先出圖給 Jackson 看，不要直接從遊戲裡的小佔位模型建模。完整的生成流程、prompt 範本和常見失敗見 `imdoing-char-design-sheet`。

## 一致性檢查（交出前逐項看）

把四個視圖並排放大檢查，有任何一項不過就重生或手改：

- [ ] 道具在同一隻手：FRONT 的右邊＝角色的左手；BACK 會左右對調。主角婚戒在**左手**、打價槍位置以 FRONT 為準。
- [ ] 尾巴、掛包、耳機線、背包在 BACK／SIDE／TOP 的位置互相對得上。Griffin 的 FRONT 把尾巴畫在另一邊，最後依 BACK＋SIDE＋TOP 三票為準——**這種矛盾要在建模前提出來，或先改圖**。
- [ ] 戰國主題：刀、算盤、戒指的位置和形狀在每個視圖一致，刀不能穿過身體（戰國圖已知有錯，要先改圖）。
- [ ] SIDE 沒有側面眼睛、臉沒有被頭髮完全蓋住、耳朵不太後。
- [ ] 後腦和頸後是圓的，頸後不是衣服顏色（學生重做的教訓）。
- [ ] 腳在 SIDE 位於軀幹正下方，不偏前（NUL 的教訓）。
- [ ] 胸章、徽章、配色和原設定一致。
- [ ] 尺寸 1152×864；人物腳底大約在 y≈495，FRONT 中心約 x≈210–225、BACK 約 x≈580–600、SIDE 前緣約 x≈860–915（voxkit 會再量，但差太多代表版面跑掉）。

## 修圖（不重生整張）

小錯（道具換手、尾巴方向、顏色）優先在原圖上局部改：
- 用 GenerateImage 的編輯模式只改出錯的視圖，或用 PIL 鏡像／貼補。
- 改完重新跑一致性檢查。
- 舊版保留成 `_v1.jpg`（例如 `14_protagonist_sengoku_apose_narrow_v1.jpg`），不要覆蓋掉唯一的舊圖。

## 放進 repo（t55u：設計圖做好就直接放 repo）

照 `imdoing-char-git` 的「docs 直推 main」：
1. 複製圖到 `docs/concepts/elite-apose/NN_<id>_apose.jpg`，做正面預覽（裁 FRONT，存 `previews/NN_<id>_front.jpg`）。
2. 更新 `docs/concepts/elite-apose/README.md` 表格；需要時重做 `previews/preview_elites.jpg`／`preview_npcs.jpg`／`preview_all.jpg`。
3. 設計說明寫進 `npc_design_notes.md`（從誰的圖改的、改了什麼）。
4. commit 訊息用中文，例如「新增學生窄 A-pose 設計圖（由 Jackson 的 T-pose 改姿勢）」。

## 交給 Jackson

附上新圖（和原圖並排），說明：只改了什麼、保留了什麼、一致性檢查發現並改掉的問題、commit 連結。
他要求改圖時，回到上面的修圖段落；他點頭（或沒有異議並叫你建模）後才進 `imdoing-char-vox`。
