# 營運 HUD／情境 UI 美術 brief

- 狀態：P0＋世界標牌＋結算板已全面換皮落地（`art/ui/hud/` 分類為根目錄、`player/`、`world/`、`panels/`；完整覆蓋目錄見 [`art/ui/hud/README.md`](../../godot/game/art/ui/hud/README.md)）
- **Gemini 貼上（Ops HUD 自包含）：** [`agents/skills/ops-hud-chrome/imdoing-ops-hud-chrome.md`](../../agents/skills/ops-hud-chrome/imdoing-ops-hud-chrome.md)
- **色票同源：** [`imdoing-pause-ui-chrome.md`](../../agents/skills/pause-ui-chrome/imdoing-pause-ui-chrome.md)
- **形狀語彙來源（人眼）：** [Kirby's Dream Buffet @ GUIDB](https://www.gameuidatabase.com/gameData.php?id=1502)；截圖 `godot/game/art/ui/hud/_qa/kirby_dream_buffet_ref/`（**唔餵 AI；唔抄角色面／商標**）
- Pause 仍跟動森雙層卡；HUD **唔做成迷你 Pause**
- **生圖：** Gemini 用 Ops skill；**唔用** Canva Magic 當主路徑
- 流程：[`game-ui-ux-architect`](../../agents/skills/game-ui-ux-architect/SKILL.md)
- 工程：`godot/game`；Filter＝**Nearest**；圖內**不寫玩家文案**（❌ 可畫入）
- 交叉：[`player-context-ui.md`](player-context-ui.md)

本檔只列 **要畫咩／檔名／尺寸**；色票、1.5D、禁止事項跟母本。

---

## 方向一句

營運板＝**甜點派對菜單板**：奶油內頁＋暖橙／蜜糖外框＋餐具圓章／緞帶標；唔係羊皮小票、唔係深色玻璃、唔係空白厚塑料框。

---

## 從截圖抽出（可抄 · 不可抄）

| 可抄（語彙） | 不可抄 |
| --- | --- |
| 暖橙／蜜糖 **ornate 外框**（角有裝飾、邊可有食物 silhouette 紋） | Kirby 面、Nintendo／系列 logo |
| 頂中 **圓章**（叉匙／店章）騎在框上 | 原作文案、關卡名 |
| 奶油／羊皮 **內頁**；邊可 **波浪／扇貝 scallop** | 直接貼 GUIDB 圖入包 |
| Focus 掣：**青綠／Mint 斜紋**＋左圓星章（對齊母本 Mint／Gold） | 原作資產再导出當正式皮 |
| 次要掣：奶油底＋左黃／金 tab；可有輕撕紙邊 | |
| 標題可用 **緞帶 banner** 形（字仍執行期疊） | |
| 高飽和糖果色溫；板「像食物道具」多過「像系統窗」 | |

**密度分級**

- **Ops HUD 常駐**（`panel_shared`）：外框＋內頁簡化版；圓章可選、紋樣要淡，半透明睇店
- **Modal／結算／大提示**：可用完整 ornate＋圓章＋緞帶（之後 Pause／結算若遷向此線再開）

---

## 而家要唔要畫？

| 類 | 要做？ | 說明 |
| --- | --- | --- |
| **HUD chrome**（P0） | **要** | 人手／向量跟上表語彙＋Cozy hex |
| 技能／道具／SKU icon | **唔使今輪** | 已有 |
| Pause 全套 | **唔使** | 已有；語彙可後遷 |
| 觸控 VJ chrome | **唔使** | 另開 |

---

## P0 — 必做（8 張）＋分類擴充（7 張）

完整同名覆蓋索引見 [`godot/game/art/ui/hud/README.md`](../../godot/game/art/ui/hud/README.md)。

| # | 路徑（`art/ui/hud/` 下） | 實作尺寸 | 狀態 | 用途 |
| --- | --- | --- | --- | --- |
| 1 | `panel_shared.9.png` | 512×256（中間淨色） | ✅ | 左上手稿＋任務板；9-slice ~24；**簡化版菜單板框** |
| 2 | `pause_fab.png` | 128×128 | ✅ | VJ 圓形暫停小掣（奶油＋蜜糖細環＋可可雙豎線） |
| 3 | `player/radial_cancel.png` | 128×128 | ✅ | 圓盤中心 ❌（珊瑚紅軟糖圓鈕） |
| 4 | `player/skill_well.png` | 160×160 | ✅ | 技能格空井（甜點碟／軟糖邊） |
| 5 | `player/skill_well_focus.png` | 160×160 | ✅ | 技能瞄準／被動常駐／Buff 暖金圓井 |
| 6 | `player/bag_well.png` | 160×160 | ✅ | 道具格空井（奶油薄荷圓角小碟） |
| 7 | `player/stam_track.png` | 192×32 | ✅ | 耐力槽底 |
| 8 | `player/stam_fill.png` | 192×32 | ✅ | 耐力填充（薄荷健康態） |
| 9 | `player/stam_fill_low.png` | 192×32 | ✅ | 低耐力警告（`<35%` 暖橙珊瑚填充） |
| 10 | `player/carry_focus.png` | 96×96 | ✅ | 持貨焦點空框（暖金 1.5D） |
| 11 | `player/carry_well.png` | 96×96 | ✅ | 持貨五格展開時的非焦點鄰格 |
| 12 | `world/mood_badge_pill.9.png` | 128×48（2× Retina） | ✅ | 客人／小偷關鍵狀態膠囊（2× 防摺疊 9-slice） |
| 13 | `world/world_tag_pill.9.png` | 160×56（2× Retina） | ✅ | 補貨倉／熟食檔／魚缸 Cozy 世界標牌 |
| 14 | `world/world_count_chip.9.png` | 96×40（2× Retina） | ✅ | 持貨 `×n` 與技能槽號 `1–5` 迷你角標 |
| 15 | `panels/closeout_panel.9.png` | 512×320 | ✅ | 每日結算板主外框（可由 Canva 透明底匯出覆蓋） |
| 16 | `panels/closeout_card.9.png` | 320×240 | ✅ | 每日結算子卡片（可由 Canva 透明底匯出覆蓋） |

輸出：`godot/game/art/ui/hud/`。檢收：真 alpha（RGBA）、無烤字、色票跟母本、高解析圓弧素材使用 `TEXTURE_FILTER_LINEAR`（`panel_shared.9.png` 維持 `NEAREST`）。

## P1

時計盤／針、CD 環、well focus——可程式代替則跳。圓章／緞帶可作獨立小素材疊在板上。

## 工程掛載

`res://art/ui/hud/<子夾>/<檔名>` 統一由 `scripts/ui/hud_chrome_art.gd` 快取載入 → `hud.gd`（VJ `pause_fab`／每日結算板）／`skill_menu.gd`／`player_floor_bars.gd`／`player_carry_strip.gd`／`player_bag_diamond.gd`／`player_skill_pips.gd`／`customer/customer_mood_badge.gd`／`ui/world_tag_label.gd`（`world_build.gd`）。道具環主路徑已廢，**唔刪**斜十字預視。契約測試：`tools/test_hud_chrome_art.py`。
