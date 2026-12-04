# LOADING 畫面設計（Loading Screen）

- 工程活線：`godot/game`。起始畫面見 [`titlescreen.md`](titlescreen.md)；互動版準備回合見 [`interactiveprep.md`](interactiveprep.md)。
- 模組落點：`godot/game/scripts/ui/loading_screen.gd`
- 圖庫目錄：`godot/game/art/ui/loading/`

## 1. 隨機圖庫機制

- 所有 Loading 背景圖統一放置於 `godot/game/art/ui/loading/`（支援 `.jpg`／`.png`／`.webp`，例如 `loading_01.jpg`、`loading_02.jpg`…）。
- 每次觸發 Loading 時自動掃描該目錄並**隨機選取一張圖片**作全螢幕背景（`STRETCH_KEEP_ASPECT_COVERED`）；日後擴充圖庫只需放入新圖檔，無須修改程式。

## 2. 畫面構成與下方進度條

- 全螢幕背景圖搭配底部漸層／半透明深色底條，確保下方進度資訊清晰可讀。
- 畫面下方顯示：
  - 載入文案（`Loc.t("loading.label")`，如「載入中…」）與百分比數值（`0%`–`100%`）。
  - 進度條（沿用 `PauseChrome` 暖米底＋亮黃進度填充風格）。

## 3. 觸發時機

- **起始畫面 → 互動版準備回合**（繼續遊戲／選完劇本進入店舖）
- **互動版準備回合 → 開始營業**（大門確認開店進入營運日）
- **營運日結算 → 返回互動版準備回合**
- 保留最小過場時間（約 `0.45s`）與淡入／淡出過場，確保畫面切換流暢不閃爍。
