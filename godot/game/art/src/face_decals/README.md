# 臉部貼花（issue #200）

每個角色一個資料夾 `<id>/`，放 3 到 5 張小圖（正面、3/4、側面）和一份 `decals.json`。
`tools/voxel_rig_bake.py` 烘焙時依 16 向的 k 選圖，按 `head_anchor` 投影到畫布（會跟著 idle／walk 的 bob 和 lean 走），再疊可重複使用的 2D 修正層。

沒有這個資料夾的角色，烘焙輸出與加貼花之前逐 byte 相同。VOX 本體不改；現行「側面不出側眼」的 exposure 規則仍只套在 VOX 上。

## decals.json

```json
{
  "id": "thief_remake",
  "head_anchor": [29.5, 38.0, 83.0],
  "clip": "alpha",
  "facings": {
    "0":  {"image": "front.png", "pivot": [16, 14], "ox": 0, "oy": 0},
    "2":  {"image": "three_quarter.png", "pivot": [12, 14], "ox": 0, "oy": 0},
    "4":  {"image": "side.png", "pivot": [3, 14], "ox": 0, "oy": 0},
    "12": {"image": "side.png", "pivot": [3, 14], "ox": 0, "oy": 0, "flip_x": true}
  },
  "touchup": {
    "facings": {
      "4": {"image": "touchup_side.png", "pivot": [4, 18], "ox": 0, "oy": 0}
    },
    "stamps": [
      {"kind": "nose_tip", "facings": [3, 4, 5], "color": [180, 140, 120], "ox": -7, "oy": 4},
      {"kind": "chin",     "facings": [3, 4, 5], "color": [170, 130, 110], "ox": -5, "oy": 12},
      {"kind": "sideburn", "facings": [3, 4, 5], "color": [74, 47, 35], "ox": -2, "oy": -4}
    ]
  }
}
```

- `head_anchor`：翻轉後的格子座標，用身體矩陣投影到固定畫布（腳在 `CANVAS_R, CANVAS_TOP`）。
- `pivot`：圖上哪一個像素對齊投影點 + `(ox, oy)`。`flip_x` 時會沿水平鏡像，pivot.x 跟著翻。
- `clip: "alpha"`：貼花不會畫到精靈原本全透明的像素上。
- `touchup.stamps`：`nose_tip`／`chin`／`sideburn` 三種可重用剪影，按角色上色；k≥8 預設水平翻轉並把 `ox` 取反。

側向（約 k=3–5、11–13）的貼花取自設計圖側臉，並補上從正面五官來的側眼（設計圖 SIDE 本身依 exposure 規則不畫側眼）。
