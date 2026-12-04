# 營運 HUD／UI 圖示分類目錄（同名覆蓋即換皮）

本目錄將所有營運介面與世界標牌素材按「顯示位置」分夾整理。
**日後想替換任何圖示或底框，只要準備一張透明底 RGBA PNG，直接用相同檔名覆蓋對應檔案即可在遊戲內即時生效（無需改程式碼）。**

> 共用載入器：`godot/game/scripts/ui/hud_chrome_art.gd`  
> 全遊戲色票母本：`agents/skills/ops-hud-chrome/imdoing-ops-hud-chrome.md`

---

## 1. 常駐螢幕 HUD（`art/ui/hud/` 根目錄）

| 檔名 | 建議尺寸 | 用途／顯示位置 | 備註 |
|---|---|---|---|
| `pill_chip.9.png` | 9-slice 橫向膠囊 | 左上三顆狀態膠囊底板（時間／金錢／評價） | `hud.tscn` 直接引用 |
| `clock_face.png` | 516×516 | 左上時間膠囊的時鐘面 | 針由 `hud_clock_hands.gd` 繪製 |
| `icon_money.png` | 516×516 | 左上金錢膠囊圖示 | |
| `icon_rating.png` | 516×516 | 左上評價星星圖示 | |
| `panel_shared.9.png` | 512×256 | 左上任務板外框（9-slice `24px`） | `hud.tscn` 直接引用 |
| `pause_fab.png` | 128×128 | 右上角圓形暫停浮動鈕（開啟虛擬搖桿時顯示） | 透明底圓鈕 |

---

## 2. 角色身旁情境 UI（`art/ui/hud/player/`）

| 檔名 | 建議尺寸 | 用途／顯示位置 | 對應腳本 |
|---|---|---|---|
| `bag_well.png` | 160×160 | 主角左側「道具斜十字」4 個圓角槽碟 | `scripts/player/player_bag_diamond.gd` |
| `carry_focus.png` | 96×96 | 主角腳下「目前持貨焦點」暖金方框 | `scripts/player/player_carry_strip.gd` |
| `carry_well.png` | 96×96 | 長按 LB／按 Y·I 展開五格時的非焦點鄰格框 | `scripts/player/player_carry_strip.gd` |
| `stam_track.png` | 192×32 | 主角腳下「耐力條」膠囊外軌 | `scripts/player/player_floor_bars.gd` |
| `stam_fill.png` | 192×32 | 主角腳下「耐力條」填充（正常 ≥35%） | `scripts/player/player_floor_bars.gd` |
| `stam_fill_low.png` | 192×32 | 主角腳下「耐力條」填充（偏低 <35%） | `scripts/player/player_floor_bars.gd` |
| `skill_well.png` | 160×160 | 技能圓井（常態／冷卻中；頭頂技能點與 RB 技能環共用） | `player_skill_pips.gd`、`skill_menu.gd` |
| `skill_well_focus.png` | 160×160 | 技能圓井（瞄準中／被動常駐／Buff 啟用） | `player_skill_pips.gd`、`skill_menu.gd` |
| `radial_cancel.png` | 128×128 | 長按 RB 技能環正中央「取消 ❌」圓鈕 | `scripts/skill_menu.gd` |

---

## 3. 世界空間標牌與氣泡（`art/ui/hud/world/`）

| 檔名 | 建議尺寸 | 用途／顯示位置 | 備註 |
|---|---|---|---|
| `mood_badge_pill.9.png` | 128×48（2× Retina） | 客人／小偷頭頂關鍵狀態膠囊（找不到、排隊、小偷等） | 請保留純白／淺灰底，執行期自動染奶油／珊瑚／薄荷色 |
| `world_tag_pill.9.png` | 160×56（2× Retina） | 店內家具世界標牌（補貨倉件數 `188件`、熟食檔攤、魚缸 `鯖魚 12條`） | 含奶油底與蜜糖邊，直接覆蓋即可全場換皮 |
| `world_count_chip.9.png` | 96×40（2× Retina） | 迷你數字角標底板（持貨 `×10`、技能環槽號 `1–5`） | 請保留純白底，執行期自動染焦點可可色／一般奶油色 |

> 另外：熟食客人頭頂的對話氣泡位於 `art/ui/guest/request_bubble.png`。

---

## 4. 營運大面板與結算板（`art/ui/hud/panels/`）

| 檔名 | 建議尺寸 | 用途／顯示位置 | 備註 |
|---|---|---|---|
| `closeout_panel.9.png` | 512×320 | 每日打烊結算畫面主外框（9-slice 四邊 `48px`） | 可由 Canva 透明底 PNG 匯出覆蓋 |
| `closeout_card.9.png` | 320×240 | 每日結算內頁子卡（任務卡／營業額卡／分店卡；9-slice `28px`） | 可由 Canva 透明底 PNG 匯出覆蓋 |

---

## 5. 其他遊戲圖示位置速查

- **貨品 SKU 圖示**：`godot/game/art/ui/sku/<sku_id>.png`
- **技能圖示**：`godot/game/art/ui/skill/<skill_id>.png`
- **暫停選單按鈕與面板**：`godot/game/art/ui/pause_menu_ui/PNG/`
- **準備選單分類圖示**：`godot/game/art/ui/prep/`
- **家具預覽圖**：`godot/game/art/ui/furniture/`

## 覆蓋圖示小貼士

1. 請匯出 **PNG（RGBA 透明底）**，圖內**不要烤入文字**（文字由 Godot 依多語系字表動態疊加）。
2. 9-slice（檔名含 `.9.png`）請保持**中央區域平坦淨色**、四角圓弧對稱，拉伸時才不會變形。
3. 覆蓋完成後打開 Godot 編輯器（或重新啟動遊戲）即會自動重新匯入生效。
