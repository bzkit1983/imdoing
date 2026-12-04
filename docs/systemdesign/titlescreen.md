# 起始畫面與主選單（Title Screen & Start Menu）

- 工程活線：`godot/game`。互動版準備回合見 [`interactiveprep.md`](interactiveprep.md)；存檔規格見 [`savesystem.md`](savesystem.md)。
- 模組落點：`godot/game/scripts/ui/title_screen.gd`
- 背景資源：`godot/game/art/ui/title_bg.jpg`

## 1. 啟動流程

- 進入遊戲後先顯示**起始畫面**（全螢幕背景圖 `title_bg.jpg`）。
- 畫面正中央以**暫停選單（`PauseChrome`）按鈕風格**顯示主選單按鈕列，支援手掣（左搖桿含回中防抖／D-Pad／行動鍵）、鍵盤與滑鼠點擊。

## 2. 選單項目（依存檔狀態動態顯示）

- **沒有存檔記錄（無 `user://save.json`）**：
  - **開始新遊戲**
- **已有存檔記錄（存在合法 `user://save.json`）**：
  - **繼續遊戲**
  - **清除記錄**（呼叫系統設定中的清除記錄功能，附二次確認視窗；清除完成後即時刷新為「開始新遊戲」）

## 3. 各項行為

- **繼續遊戲**：讀取既有存檔並直接進入**互動版準備回合**。
- **開始新遊戲**：
  - **測試版（`ProductVersion.TEST_TOOLS`）**：暫時彈出**劇本選擇頁**（`prep_menu` 的 `"scenario"` 頁），選完劇本後進入互動版準備回合。
  - **正式版（`not ProductVersion.TEST_TOOLS`）**：略過劇本選擇，直接進入**劇情模式**（序章）。
- **清除記錄**：彈出確認視窗，確認後清除本機存檔並重置遊戲狀態，留於起始畫面並顯示「開始新遊戲」。
