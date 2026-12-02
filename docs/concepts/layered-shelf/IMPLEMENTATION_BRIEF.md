# 分層貨架（layered runtime shelf）— 實作簡報 / Implementation brief for Cursor

> **PR 狀態：請勿合併，待審。** 本 PR 只加素材、烘焙腳本與本簡報；**沒有改任何遊戲程式**，現役 `shelf_<cat>_fill_<n>_<k>.png` 不動。
> Status: assets + bake scripts + this brief only. No game code changed, live shelf models untouched.

## 0. What this is

Instead of pre-baking every stock combination (`shelf_dry_fill_{0..3}_{0..3}.png`), the shelf is drawn from **layers**:

```
shelf_base  →  [board 0 goods → occluder_board0]  →  [board 1 goods → occluder_board1]  →  [board 2 goods → occluder_board2]
```

Goods are small per-SKU sprites placed on 12 slots (3 boards × 4). Any SKU on any slot, mixing allowed. The **occluder** layers re-draw the parts of the shelf that must sit in front of the goods (lip of the board above, price clips, side uprights), so the goods look tucked inside the shelf. Result matches the full 3D render (see `layered_check_can_fill0123_4facings.jpg` and `_check/f*_stats.json`).

Assets are **dry s2b voxel shelf** (the new Rodin→GLB→voxelized shelf, 256×86×144 voxel) × 4 facings × 9 SKUs. Frozen/ice fixtures are **not made yet** (same pipeline, other base GLB). Everything is staged under `docs/concepts/layered-shelf/` **on purpose** (no `.import` files exist for it; move into `godot/game/art/` and let Godot import when wiring).

## 1. Files

```
docs/concepts/layered-shelf/
  shelf_dry/f{0..3}/            facing k: 0 S(front to camera) · 1 E · 2 N · 3 W   (same k as Vox.k_from_facing(facing, 4))
      shelf_base.png            empty shelf (no goods)
      occluder_board0..2.png    same size + same origin as shelf_base, transparent except the in-front shelf pixels
      slots.json                everything below (anchors, order, goods metadata)
      x4/…                      4x copies of the same layers (hi-res/QA only; game uses the 1x files)
  goods/f{0..3}/<sku>.png       9 SKUs: can snack soda icecream cup drink milk rice meat   (x4/ copies too)
  layered_check_can_fill0123_4facings.jpg   2D composite, can, fill_0..3 × 4 facings (game size ×3 nearest)
  _check/f*_stats.json          2D composite vs 3D render error (see §8)
  src_glb/                      source GLBs (shelf_dry_empty + 9 goods), voxelize+bake inputs
tools/layered_shelf/            build_all.sh · voxelize_prop.py · bake_layers.py (Blender) · compose_layers.py · check_image.py
```

Scale: **1 voxel = 0.5 px** at game size (identical to the old shelf sprites). All 1x layers are an exact nearest-neighbour 1/4 of the x4 layers.

## 2. Anchors (slots.json)

All numbers are **sprite pixels at game size**, origin = top-left of `shelf_base.png`.

* `shelf.size` — size of `shelf_base.png` and of every occluder (identical canvas, so draw them at the same position as the base, no offsets).
* `shelf.ground_origin` — (x, y) of the shelf footprint centre on the floor, inside the sprite. Same meaning as `ax/ay` in `art/sprites/anchors.json`. **The shelf node position = this point**: `base.offset = -ground_origin` (what `Vox.apply` already does with `ax/ay`). `fw/fh` for `Vox.fit` can stay as the old shelf's (128×64 for f0/f2, 64×128 for f1/f3); apply one uniform scale to the whole layer stack (see §6).
* `slots[12]` — `{board, slot, local_xy, world_xy, z_base, anchor:[x,y]}`; `anchor` = where the goods sprite's own anchor must land (bottom-centre of the item on the board top), in shelf-sprite px. `slot` 0..3 is left→right in the **shelf's own frame**; for f1/f3 the same slots run along the screen's vertical axis (and overlap in depth).
* `goods.<sku>` — `{file, size, anchor:[AX,AY], dims_voxel, y_center, scale_ratio, scaled_by_footprint}`. All goods of one facing share the same anchor (AX,AY), so **sprite top-left = slot.anchor − goods.anchor** for every SKU. The sprite already contains its own depth offset (`y_center`; cup/rice/meat sit slightly further back so their front stays on the board) — don't add any.
* `boards[b].draw_slots_back_to_front` — draw order inside a board (matters on f1/f3 where slots overlap; f0 slots never overlap, f2 same).
* `fill_levels` — board indices that are populated for fill 0..3.

## 3. Draw order (per shelf, one facing)

```
draw shelf_base
for board in 0,1,2:                       # bottom → top
    for slot in boards[board].draw_slots_back_to_front:
        if slots_sku[board][slot] != "": draw goods sprite at slot.anchor − goods.anchor
    draw occluder_board<board>            # always, even if the board is empty (it is then an exact copy of base pixels → harmless)
```

The occluder of board *b* is valid for **any** SKU/subset on that board (verified: "nearer than any goods type" ≡ "nearer than every goods type" for all 4 facings, 0 px disagreement). Do **not** skip it for an empty board unless you want to save draw calls; skipping is also visually identical.

## 4. One SKU per shelf, mixing supported

* Game rule (Jackson t196u): a shelf holds **one SKU**. Default fill = every populated slot uses `shelf.sku`.
* The data model stays mixed-capable: a `Array[String]` of 12 entries (`board*4+slot` → sku or ""), generated from `shelf.sku`/`count` for now. Rendering never assumes uniformity.
* The art system is category-agnostic: it works for any of the 9 SKUs on the dry base. In game only dry SKUs (`can snack cup`) live on dry shelves; `grain`, `soy_sauce` have no GLB/sprite yet (fall back to the old icon). Frozen (`drink milk soda`) and ice (`icecream meat rice`) are baked **here** on the dry base only as a technical proof; real frozen/ice fixtures need their own base + occluders + slots (same scripts, other base GLB; slot z/xy will differ).

## 5. fill 0..3 → boards

Keep today's `Shelf.fill_level()` (0 empty · 1 <34% · 2 <67% · 3 full) as the *minimum* integration: **fill n = boards 0..n−1 fully populated** (4 slots each), i.e. `fill_levels` in slots.json. This reproduces the old `shelf_<cat>_fill_<n>_<k>` semantics.
Optional finer step (supported by the layers, no new art): `n_slots = ceil(12 * count / capacity)`, fill order board 0 slot 0..3, board 1 …; any subset is valid.

## 6. Where it goes in the engine (do not replace live models)

`Shelf._refresh()` currently sets `body` (Sprite2D via `Vox.apply(shelf_<cat>_fill_<n>, k)`) and a `_goods` icon Sprite2D (`SkuIcons`, z_index 1). Suggested minimal wiring, **behind a flag**, default off:

* New node `LayeredShelf` (Node2D) added as a child of the shelf node when the flag is on and `res://art/layered_shelf/shelf_<cat>/f<k>/slots.json` exists; else keep the old path. Old `body`/`_goods` hidden when layered is shown.
* Children of `LayeredShelf`, **in tree order, no z_index tricks**: `Base` Sprite2D, then per board the goods Sprite2D(s), then `Occluder<b>` Sprite2D — Godot draws siblings in tree order. All `centered=false`, `texture_filter=NEAREST`, `offset = -ground_origin` for Base/Occluders; goods `position = slot.anchor − ground_origin − goods.anchor`.
* One uniform `scale` on `LayeredShelf` (what `Vox.fit(spr, rect.size)` computes) so layers never drift apart.
* Rebuild only the goods/occluder children when `sku` / `count` / `facing` change (same trigger as `_fill_level`/`k` today). Use a Sprite2D pool of 12.

## 7. Y-sort with the rest of the scene

The shelf is one `StaticBody2D` in `World` (`y_sort_enabled = true`), sorted by its `position.y` (= footprint centre). Because base + goods + occluders are **children of that one node**, the whole stack sorts as a single unit exactly like today's single sprite — customers/players walking in front or behind the shelf need no change. **Do not** give children their own `y_sort`/`z_index` (that would let customers slip between goods and occluder). The `Label` and `Vox.fit` collision rect are unchanged.

## 8. Quality / known limits

* 2D composite vs full 3D render (mean abs error over RGB, game size; `can` fill_1/2/3 and a 12-slot 9-SKU mix): f0 1.6/3.3/6.5/mix 5.0 · f1 0.2/0.2/3.1/2.1 · f2 0.1/0.1/1.9/1.4 · f3 0.1/0.2/4.1/2.7. Occlusion and draw order match; remaining difference is **missing cast shadows** (below).
* **Shadows are not in the layers.** In 3D the sun casts a soft shadow of each good to the right and on the board below. Options for later (optional): a multiply-blend shadow layer per SKU (+ clip to the board), or bake a soft contact shadow into each goods sprite's lower-right.
* Side facings (f1/f3): the end uprights hide most of the lower boards in the pre-existing shelf geometry; only the top board's goods read clearly. This matches the 3D render.
* f1/f3 with **empty slots mixed between filled ones** on the same board: occluder is exact for a full board and for any contiguous subset in front; a rare pixel row where a far goods peeks past the lip when its near neighbour is missing is not covered (not seen in the 12-slot mix test). Fill bottom→top, near→far to avoid it.
* Goods are baked at **H = 31.5 voxel** (board clearance: 34 board0→1, 36 board1→2). Flat items (`rice`, `meat`) are scaled by footprint (max 44 wide × 34 deep): rice 44.0×30.5×21.1, meat 35.9×34.0×11.4. Cup is 29.4×29.4×31.5.
* Board tops of the s2b voxel shelf are z = 18 / 62 / 106 (`ZB`); an earlier prototype used 16 for board 0 (goods sunk 2 voxel) — fixed here.

## 9. Rebuild

```
BLENDER=/path/to/blender tools/layered_shelf/build_all.sh [--refs]
```
Local Blender + python3 (numpy, Pillow). ~10 min. `--refs` also renders the 3D reference images used for `_check/f*_stats.json`. Inputs: `docs/concepts/layered-shelf/src_glb/*.glb`. Output goes back into `docs/concepts/layered-shelf/`.
