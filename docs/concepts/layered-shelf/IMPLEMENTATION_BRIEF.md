# 分層貨架（layered runtime shelf）— 實作簡報 / Implementation brief for Cursor

> **PR 狀態：請勿合併，待審。** 只加素材、烘焙腳本與本簡報；**沒有改任何遊戲程式**，現役 `shelf_<cat>_fill_<n>_<k>.png` 不動（本機沒有 Godot，無法跑實機驗證，所以不接線）。
> Status: assets + bake scripts + this brief only. No game code changed, live shelf models untouched.

## 0. What this is

Instead of pre-baking every stock combination (`shelf_dry_fill_{0..3}_{0..3}.png`), the shelf is drawn from **layers**:

```
shelf_base → [board 0: back row, front row → occluder_board0] → [board 1: …→ occluder_board1] → [board 2: …→ occluder_board2]
```

Goods are small per-SKU sprites placed on **24 slots (3 boards × (4 front + 4 back))**. Capacities are **4 / 8 / 12 / 24**: 12 front slots, and 24 adds the 12 back slots. The shelf shows the **actual count** (any n, not only the four capacities). The **occluder** layers re-draw the parts of the shelf that must sit in front of the goods (lip of the board above, price clips, side uprights), so goods look tucked inside the shelf. Result matches a full 3D render (§9).

Assets: **dry s2b voxel shelf** (256×86×144 voxel) × 4 facings × 9 SKUs. The dry shelf only holds `can snack cup` in game, but the art/system works for any of the 9 SKUs (`soda icecream drink milk rice meat` too). Frozen/ice fixtures are not made yet (same pipeline, other base GLB). Everything is staged under `docs/concepts/layered-shelf/` on purpose (no `.import` files; move into `godot/game/art/` and let Godot import when wiring).

## 1. Files

```
docs/concepts/layered-shelf/
  shelf_dry/f{0..3}/            facing k: 0 S(front to camera) · 1 E · 2 N · 3 W   (same k as Vox.k_from_facing(facing, 4))
      shelf_base.png            empty shelf (no goods)
      occluder_board0..2.png    same canvas + same origin as shelf_base; transparent except the in-front shelf pixels
      slots.json                everything below: anchors, fill order, per-SKU slot layouts, goods metadata
      x4/…                      4x copies of the same layers (QA only; game uses the 1x files)
  goods/f{0..3}/<sku>.png       9 SKUs: can snack soda icecream cup drink milk rice meat   (x4/ copies too)
  layered_check_can_n4_8_12_24_4facings.jpg   2D composite, can ×4/8/12/24 × 4 facings (game size ×3 nearest)
  _check/                       per-facing check composites + f*_stats.json (2D vs 3D render error, §9)
  src_glb/                      source GLBs (shelf_dry_empty + 9 goods)
tools/layered_shelf/            build_all.sh · shelf_layout.py (slot rules + fill order) · voxelize_prop.py · bake_layers.py (Blender) · compose_layers.py · check_image.py
```

Scale: **1 voxel = 0.5 px** at game size (same as the old shelf sprites). All 1x layers are an exact nearest-neighbour 1/4 of the x4 layers.

## 2. Layers, anchors, canvas

All numbers are **sprite pixels at game size**, origin = top-left of `shelf_base.png`.

* `shelf.size` — size of `shelf_base.png` **and of every occluder** (identical canvas → draw them at the same position as the base, no offsets).
* `shelf.ground_origin` — (x, y) of the shelf footprint centre on the floor, inside the sprite. Same meaning as `ax/ay` in `art/sprites/anchors.json`; shelf node position = this point (`offset = -ground_origin`, what `Vox.apply` already does).
* `goods.<sku>` — `{file, size, anchor:[AX,AY], dims_voxel, y_center, scaled_by_footprint, back_layout_lower_boards, y_front/y_back_*, back_edge_max_y}`. **All goods of one facing share the same sprite anchor (AX,AY)** (bottom-centre of the item on the board top), so **sprite top-left = slot.anchor − goods.anchor** for every SKU. One sprite serves every slot and both rows (orthographic: a slot further back is the same picture, only moved).
* The sprite already contains the front-row depth offset of its SKU (`cup/rice/meat` sit slightly further back so their front stays on the board). Never add anything; `slot.anchor` already accounts for it.
* `anchor` = `floor(anchor_x4 / 4)`. A few back-row x (e.g. −99, −81) are odd voxels = half a game pixel; the x4 files/`anchor_x4` are exact, the 1x position is floored (the 2D-vs-3D check in §9 is measured with exactly this rounding).

## 3. slots.json (schema 2)

```
shelf, boards[3] {board, z_base_voxel, occluder}, capacities [4,8,12,24],
fill_order[24] {n, board, row:"front"|"back", slot:0..3},  fill_rule,
goods{sku}, layouts{sku}{board0|board1|board2} -> 8 entries, draw_order (text)
layouts entry: {row, slot, local_xy:[x,y] (shelf frame, voxel), world_xy (rotated for this facing), depth (= world y; larger = farther), anchor:[x,y], anchor_x4:[x,y]}
```

* **Positions differ per SKU** (back-row x/y depend on the goods footprint), so a slot is addressed as `(board,row,slot)` and its coordinates are looked up in `layouts[sku]`. Each `layouts[sku].board<b>` list is already sorted **far → near for that facing**; when mixing SKUs on one board, sort the merged items by `depth` descending (tie: smaller `world_xy[0]` first).
* **Front row** (every board): 4 slots, x = −90, −30, 30, 90 (pitch 60), y = `y_front` (−30; −26 cup, −24 rice/meat).
* **Back row — dry/narrow goods (W ≤ 30: can snack soda icecream cup drink milk)**
  * **Top board (board 2): single line**, pitch 60, same y for all four, pushed right as far as the inner uprights (±114) allow: `x0 = floor(114 − W/2 − 180)`, x = x0, x0+60, x0+120, x0+180 (can/snack −78…102, cup −81…99). y = `y_back_top` = max(4, `y_back_end`) = **4** for can/snack/cup.
  * **Boards 0 and 1: gap layout**, x = **−99, −60, 0, 60** (4th slot at the LEFT end, hidden behind the left front item). Depth: slots overlapping a front item in x (−99) sit fully behind it: y = `y_back_end` (can −6, snack −18, cup 4); the gap slots y = `y_back_gap` = front + 12 (−18 / −18 / −14).
* **Back row — wide goods (rice 44 wide, meat 35.9)**: the gap layout would clip the upright, so they use the single line on **all three boards** (rice x −88…92 y 8, meat −84…96 y 12). `goods.<sku>.back_layout_lower_boards` = `"gap"` or `"line"`.
* Mixing wide with narrow SKUs in the **back row of boards 0/1** is not collision-checked (positions may overlap by a few voxels). Front rows and the top board mix freely.
* Back edge limit: `back_edge_max_y` ≤ 29 (meat) for all SKUs. No clipping in the 3D reference renders.
* Rules live in `tools/layered_shelf/shelf_layout.py` (single source of truth for bake + compose).

## 4. Fill order (which slot fills first, which empties first)

**Fill order = front rows first, bottom board up; then back rows, bottom board up; within a row left → right in the shelf's own frame:**

```
 1– 4  board0 front 0..3          13–16  board0 back 0..3
 5– 8  board1 front 0..3          17–20  board1 back 0..3
 9–12  board2 front 0..3          21–24  board2 back 0..3
```
(= `fill_order` in slots.json.) Consequences: capacity **4** = board 0 front; **8** = boards 0–1 front; **12** = all front; **24** = everything. Rendering is a pure function of the count: show the first `min(count, capacity)` entries. **Selling empties from the END of the list (last filled goes first): the back row top board right → left, …, then front row top board right → left, … down to board 0 slot 0.** Nothing per-slot needs saving. With mixed SKUs keep a `Array[String]` of up to 24 entries in fill order (entry k → slot `fill_order[k]`); selling pops from the end (or removes a specific SKU and compacts — your call; layers don't care).

This replaces `fill_level()`-style stock levels (old fill_n = n boards of 4). If you want to keep old behaviour exactly: fill n ⇒ count = 4n.

## 5. Draw order (per shelf, one facing)

```
draw shelf_base
for board in 0,1,2:                      # bottom → top
    items = occupied slots of that board, positions from layouts[sku]
    for item in sorted(items, by depth descending):   # far -> near; back row before front row on f0, front before back on f2, mixed on f1/f3
        draw goods sprite at slot.anchor − goods.anchor
    draw occluder_board<board>           # always, even if the board is empty (then it only repaints base pixels → harmless)
```

Occluder of board *b*: **one per board**, built from the union of both rows (depth render of all 8 slots), "shelf nearer than every goods type covering that pixel" over all 9 SKUs. Valid for any SKU/subset (§9). Not per SKU, not per row.

## 6. One SKU per shelf, mixing supported

* Game rule (Jackson t196u): a shelf holds **one SKU**. Default fill = every shown slot uses `shelf.sku`.
* Keep the data model mixed-capable (array of SKU per fill index); rendering never assumes uniformity.
* In game the dry shelf holds only `can snack cup`; `grain`, `soy_sauce` have no GLB/sprite yet (old icon fallback). The other 6 SKUs are baked **on the dry base only as a technical proof**; real frozen/ice fixtures need their own base + occluders + slots.

## 7. Where it goes in the engine (do not replace live models)

`Shelf._refresh()` sets `body` (Sprite2D via `Vox.apply(shelf_<cat>_fill_<n>, k)`) and a `_goods` icon Sprite2D. Suggested wiring, **behind a flag, default off** (not done in this PR):

* New `LayeredShelf` Node2D child of the shelf node when the flag is on and `res://art/layered_shelf/shelf_<cat>/f<k>/slots.json` exists; else the old path. Old `body`/`_goods` hidden meanwhile.
* Children **in tree order, no z_index tricks**: `Base`, then per board the goods Sprite2Ds, then `Occluder<b>` — Godot draws siblings in tree order. All `centered=false`, `texture_filter=NEAREST`; Base/Occluders `offset = -ground_origin`; goods `position = slot.anchor − ground_origin − goods.anchor`.
* One uniform `scale` on `LayeredShelf` (what `Vox.fit(spr, rect.size)` computes) so layers never drift apart. Floats will blur 1/2-px anchors only if you scale by a non-integer with filtering — keep NEAREST.
* Rebuild goods/occluder children only when `sku` / `count` / `facing` changes. Pool of 24 Sprite2D. Capacity: `Shelf.capacity` ∈ {4, 8, 12, 24} → at most `capacity` entries of `fill_order` are used. (The current `Tuning.SHELF_CAP` / `fill_level()` assume the old 3-step model; changing capacity values is a game-design change, not part of this PR.)

## 8. Y-sort with the rest of the scene

The shelf is one `StaticBody2D` in `World` (`y_sort_enabled = true`), sorted by its `position.y` (= footprint centre). Because base + goods + occluders are **children of that one node**, the whole stack sorts as a single unit like today's single sprite — customers/players need no change. **Do not** give children their own `y_sort`/`z_index` (customers could slip between goods and occluder). `Label` and `Vox.fit` collision rect unchanged.

## 9. Quality / known limits

* 2D composite vs full 3D render, mean abs error over RGB at game size (can ×4 / ×8 / ×12 / ×24 · 7-SKU mix ×24 · 9-SKU mix ×12 · rice ×24 · meat ×24):
  f0 1.6 / 3.3 / 6.5 / 10.1 · 9.6 · 6.3 · 11.8 · 9.8   f1 0.2 / 0.2 / 3.1 / 7.9 · 7.4 · 3.0 · 8.4 · 6.1   f2 0.1 / 0.1 / 1.9 / 2.3 · 2.2 · 1.4 · 2.8 · 1.9   f3 0.2 / 0.2 / 4.2 / 7.1 · 6.1 · 3.5 · 4.9 · 4.1 (`_check/f*_stats.json`; `*_2d.png` vs `*_3d.png`).
  Occlusion and draw order match; the remaining difference is **missing cast shadows** (below) and, on the dense 24 case, the sun shadow of back goods falling on the board.
* **No shadows yet.** In 3D the sun casts a soft shadow of each good to the right and onto the board below. Not in the layers. Later options: a multiply shadow layer per SKU (clipped to the board), or a soft contact shadow baked into each sprite's lower-right.
* **Back-row visibility is low on the lower boards by design**: the board above hides most of it (can: boards 0/1 ≈ 31–33 %, top board ≈ 84 %; cup 17–19 % / 72 %). The top board shows the single line clearly. This is a geometry limit of the shelf, not a bug.
* Occluder with partial fills: exact for a full board and for any subset of the fill order. A rare pixel row where a far good peeks past a lip when its nearer neighbour is missing is not covered (same limit as before; filling front before back, left → right avoids it).
* Occluder union: on f0/f2 the "any SKU" and "every SKU" rules differ for the top board when flat goods (rice/meat) are in the set (11 192 px f0, 1 336 px f2); we ship "every" (never paints shelf over a good). f1/f3: identical.
* Side facings (f1/f3): the end uprights hide most of the lower boards in the existing shelf geometry; only the top board's goods read clearly. Matches the 3D render.
* Goods are baked at **H = 31.5 voxel** (board clearance 34 board0→1, 36 board1→2). Flat items are scaled by footprint (max 44 wide × 34 deep): rice 44.0×30.5×21.1, meat 35.9×34.0×11.4. Cup 29.4×29.4×31.5. Board tops of the s2b voxel shelf: z = 18 / 62 / 106.

## 10. Rebuild

```
BLENDER=/path/to/blender tools/layered_shelf/build_all.sh [--refs]      # FACINGS="0 1" to limit
```
Local Blender + python3 (numpy, Pillow), no third-party services. ~6 min on 8 cores (facings bake in parallel). `--refs` also renders the 3D references for `_check/f*_stats.json`. Inputs: `docs/concepts/layered-shelf/src_glb/*.glb`; output goes back into `docs/concepts/layered-shelf/`.
