# 空乾貨貨架：局部透視烘焙試驗（輕量 E 第 1、2 項）

對應設計：[`docs/alpha/art-perspective-lite-e.md`](../../../alpha/art-perspective-lite-e.md)。只是試驗圖，遊戲資產未改。

## 怎樣重做

```
LS_PERSP_DIST=765 LS_REFS_ONLY=ref_mix24,ref_mix12,ref_rice24 \
  blender -b -P tools/layered_shelf/bake_layers.py -- docs/concepts/layered-shelf/src_glb <fine.npz> <out> 0 --refs
```

- `LS_PERSP_DIST`：相機距離（體素單位，貨架寬 256）。0 或不設＝原本正交，現有烘焙結果不變。
- `LS_REFS_ONLY`：只出 `base` 和列出的 ref 圖，跳過深度圖和單件商品精靈（試驗用）。
- 俯角仍是 45°、對準 (0,0,72)；視角只是令畫面範圍和正交版相同，**透視強弱只由距離決定**。
- 對照圖已 X×1/√2，並把每版縮放到「前緣底邊寬」和正交版相同（設計要求錨點與底邊不變）。

| 標籤 | 距離 | 畫面水平視角 |
|---|---|---|
| 輕 | 1200 | 約 16° |
| 25° | 765 | 25° |
| 30° | 633 | 30° |

## 圖

- `cmp_f0_*`：正面（facing 0）；`cmp_f1_*`：側面（facing 1）。
- `*_game.webp`：縮到遊戲尺寸（1/4，最近鄰）再放大 3 倍看。
- `base`＝空架；`ref_mix24`／`ref_mix12`／`ref_rice24`＝完整 3D 參考圖。

## 未解決

現行分層合成假設正交：同一張商品精靈靠 2D 平移放到 24 個格位，遮擋也由正交深度圖推出。
透視下各格位的商品形狀和大小不同，正式改用要二選一：

1. 每個格位各烘一張商品精靈（數量 ×24，最準確）。
2. 保留共用精靈，只把格位錨點改成透視投影位置（便宜，商品本身仍是正交形狀，差異在 25° 以內不明顯）。
