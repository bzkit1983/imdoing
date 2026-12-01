# 行商人

- 此檔定義準備期的**行商人**系統：派遣店員出行、領取獎勵、特產庫與交付任務
- 工程活線：`godot/game`（規則 `scripts/session/merchant.gd`；Prep UI `scripts/prep/prep_merchant.gd`；日結 `scripts/host/day_settle.gd`；存檔經 `game_state.gd`）
- 交叉：[`storepreparationphase.md`](storepreparationphase.md)、[`savesystem.md`](savesystem.md)、[`clerksystem.md`](clerksystem.md)、[`eliteclerk.md`](eliteclerk.md)、[`cultivation-rewards.md`](cultivation-rewards.md)、[`opsitems.md`](opsitems.md)、[`branchstore.md`](branchstore.md)
- 產品字串仍為 **v1.5.0**。存檔欄位改為 `merchant.trips` 後，**`SAVE_VERSION` 維持 11**（2026-11-30 已決，Jackson）；見 [`savesystem.md`](savesystem.md)

# 解鎖

- **劇情進程（有 `story_slot`）：** `prologue`、`chapter_01`、`chapter_02` 鎖定；破局後（例如 `theme_select`）解鎖，所有目的地一次開放
- **測試／劇本沙盒（`story_slot` 為空）：** 劇本 5（教學）、劇本 8（序章）與頭目測試劇本 6 鎖定；其餘劇本（含 9／10／11）可進入
- **不可用：** 連線對局；準備教學仍限制時。Prep 首頁圖塊只在 `PrepMerchant.allowed` 成立時出現

# 準備選單

- 首頁獨立圖塊「行商人」（貨品分類），頁面：出發列表 → 路線 → 目的地 → 確認派遣；另有只讀「特產庫」與「交付任務」
- 文案走 `Loc`（`merchant.*`）
- 派遣、領取與交付成功後立刻 `save_to_disk`；寫檔失敗則回滾該次操作（含本金、庫存與行程列表）

# 出行欄位

同時出行上限隨本店規模（`shop_scale`，活線 S1–S6）計算：`clamp(shop_scale - 1, 1, 5)`。

| 店鋪規模 | 同時出行上限 |
| --- | ---: |
| S1 | 1 |
| S2 | 1 |
| S3 | 2 |
| S4 | 3 |
| S5 | 4 |
| S6 | 5 |

- 已到期、尚未領取的行程仍佔欄，不能再派
- 換到規模較小的店（上限變低）時，超出欄位的既有行程仍可逐趟領取，只是不能新派
- 規模 S1 雇員上限為 0，但仍有 1 個行商欄；若有未派駐的精英店員，仍可派出

# 可派遣人員

- **一般店員：** 本店花名冊、尚未派駐分店、且沒有未到期行程。出行期間不可解僱、不可改派分店；開店不派出（仍留在花名冊）。日薪仍按花名冊人數扣除（`$100`／人）
- **精英店員：** 無分店 `assignment`、且沒有未到期行程。出行期間不當班、不可派駐分店
- 屬性（固定，用於路線判定）：收銀 INT 12、補貨 AGI 12、保安 STR 12，其餘為 8；清潔工三圍皆 10。精英用其當前三圍
- 一般店員以 `merchant_id` 識別（缺則補 16-byte hex）；換店快照、花名冊位置變動後行程仍跟同一人。新派的一般店員行程另存 `clerk_number`／`clerk_role` 供顯示

到期後（`merchant.day >= trip.ready`）即便尚未領獎，該員已不算「出行中」，會回到崗位／出勤；欄位要領獎後才釋放。

# 路線與目的地

三條路線，各綁一個屬性：

| 路線（id） | 屬性 | 內容 |
| --- | --- | --- |
| 投資 `invest` | INT | 出發扣本金 `$100`–`$1000`（須為 `$100` 倍數且不超過現有資金）。領取時收回本金的 **125%**（成功）或 **80%**（失敗）。不帶特產 |
| 探索 `explore` | STR | 另得清潔炸彈 `clean_bomb`；稀有結果改為安慰炸彈 `comfort_bomb`。另帶該目的地特產 |
| 商品交易 `trade` | AGI | 另得 2 件可交易普通貨；稀有結果 3 件。貨品從當時可交易池隨機抽（池空則 `can`）。另帶該目的地特產 |

可交易條件：`Tuning.SELLABLE_SKUS` 內、已開發、非僅合成、且目前可售（`is_for_sale`）。

目的地（id）：`origin`（原初）、`theme_break`（破局）、`theme_historic`（安桃山）、`theme_ritual`（儀式）、`theme_fantasy`（奇幻）、`theme_tech`（科技）、`theme_climate`（極端氣候）、`theme_mirror`（鏡子）。

特產 id 為 `<theme>.common`／`<theme>.rare`，名稱見 locale `merchant.item.*`。

# 機率與獎勵

- **投資成功率：** `min(75, 45 + 2 × max(0, 屬性 - 8))`％
- **探索／交易稀有率：** `min(20, 5 + max(0, 屬性 - 8))`％
- **額外炸彈：** 與上列判定獨立，固定 **30%** 從三款炸彈等機率抽一（安慰／清潔／壞人；`ops_items.IDS`）。投資失敗也可抽中。發放到店主NT 扭卡機庫存 `ops_item_stock`
- 行程結果在**派遣當下**擲定並寫入存檔，領取時不再重擲

# 時間與結算

- 行商自有日數 `merchant.day`（與 `day_index` 分開）。新行程 `ready = merchant.day + 1`，即下一個**正式營運日結算**後可領
- **正式日結**（`DaySettle.save_closeout` 的 `formal_day` 且非手動結束）：行商已解鎖、且 `task_test_mode == "off"` 時，`merchant.day` +1。寫檔失敗則回滾日數。精英店員測試日不當正式日結，不推進
- **提早關店**（黃昏對話確認）走正式日結，不走下列手動結束路徑
- **測試版手動結束營運日**（HUD「馬上完成營運」或暫停選單「結束本日並結算」，即 `skip_operate`）：在 `ProductVersion.TEST_TOOLS`、單人、非連線、行商已解鎖時，把所有未到期行程的 `ready` 改成當前 `merchant.day`，讓獎勵可立刻領取。**不**增加 `merchant.day`，也**不**推進以 `merchant_ready` 計時的特產培育。本機雙人或連線則維持在途。寫檔失敗會還原各趟 `ready`。這是測試版行為；正式發行前要停用，見 [#192](https://github.com/bzkit1983/imdoing/issues/192)（尚未實作）

# 特產庫與交付

- 探索／交易帶回的特產記入行商 `stock`，不進普通倉庫
- 特產庫頁只讀，不能在該頁消耗或出售
- 交付任務：每種特產 id 只能交一次。普通要 2 件獎金 `$150`，稀有要 1 件獎金 `$300`。交付後從庫扣除並標記 `delivered`

# 與貨品苗圃

- 特產可在準備首頁「貨品苗圃」當投入材料。苗圃規則見 [`cultivation-rewards.md`](cultivation-rewards.md)
- 仍保留原配方：行商已解鎖時，一件特產配一件可交易普通貨，走 `merchant.start_cultivation`。等候 `merchant.day + 4`（跟行商日數，不是 `day_index`），收成為該普通貨 **5** 件（稀有特產）或 **3** 件（普通特產）
- 其他一至三件混合投入的批次，由 `cultivation.gd` 處理，倒數用 `day_index`

# 多人

- 連線對局不開放行商圖塊，也不能派遣或領取
