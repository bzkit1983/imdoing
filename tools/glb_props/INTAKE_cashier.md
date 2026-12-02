# cashier.glb intake (2026-12-02, local Blender 5.2.5, no glbkit)

- File: cashier.glb (448 KB; Hyper3D Rodin, sent as t214u). Scripts: tools/intake_prop.py + a part-grouping script (throw-away).
- 125 mesh objects under one WORLD empty, **9,672 verts / 14,076 tris** (each part is a 108-tri bevelled box, so very light), **9 flat-colour PBR materials, 0 textures/images**, no skin, no animation.
- Materials: Caramel ABS (cabinet), Apricot ABS (counter top tiles), Biscuit ABS (register shell/tray), Graphite ABS (kick plate, register plinth, key bed), Charcoal bezel, Warm gray cassette, Sea glass display (teal), Sand keycaps, Tangerine keycaps.
- Parts by function: Kick plate x15, Cabinet course 1-3 x45 (brick-like courses), Counter tile x24, Register plinth x6, Keyboard wedge x2, Key bed + 12 Key, Upper housing, Readout housing, Clerk display surround/inset, Display post/case/gasket, Customer display, Organizer (tray: pedestal x3, back, 2 sides, 3 orange inserts, insert cassette, 2 receipt tiles).
- **bbox (glTF units, Z-up after import): x -1.000..1.000, y -0.455..0.455, z 0..1.723 -> W 2.000 x D 0.910 x H 1.723.** Origin = bottom centre (drops straight onto a footprint centre).
- Layers (z): plinth/cabinet 0..0.69, counter top 0.69..0.85 (x +-1.0, y +-0.455), register + tray stand on the top 0.85..1.37, the customer display case reaches 1.72.
- **Front axis = -Y** (same as the shelf and glbkit chars): keypad (Key bed y -0.22..0.03), keyboard wedge and both display faces look toward -Y; the register body (Upper/Readout housing, display case) is pushed toward +Y. Tray (Organizer) on the **+X** side = viewer's right from the front, i.e. tray on the left from the back — matches the design sheet.
- One connected assembly, no stray parts; parts are un-welded separate meshes.

## Proportions vs. design
Design (FEED_RODIN.md) W:D:H = 2 : 1 : ~1.1 (256 x 128 x ~140 voxel). GLB = 2 : 0.91 : 1.72. Width and depth are close; **it is ~1.57x too tall** (Rodin ignored the bbox again).
Chosen bake: x,y uniform x128 (-> 256 x 116.5 voxel, inside the 256 x 128 footprint), z squashed to 140 (x0.635). See tools/cashier_bake.py.

## Bake path
Default furniture path is now **smooth**: render the GLB mesh as-is with flattened materials (no s=2 voxelize, no black outline). Scale is unchanged: x,y uniform to 256 wide, z squashed to 140 (×0.635). Proportions are temporary until a final-art GLB arrives.
