# imdoing（活線）

v1.0 起唯一維護的 Godot 專案。從凍結的 `godot/alpha_v0_1` 複製一次而來。

- **產品版：** `2.0.0`（`config/version` · `scripts/product_version.gd` · repo `VERSION` · 字串對齊 `v2.0.0`；3D 畫面（D 路線，見 `docs/alpha/art-route-d-3d-view.md`）；上一錨點 `v1.6.0`）
- **EA 活線範圍：** **純日循環**（準備／補貨／營運／結算）。`docs/systemdesign/storysystem.md`＝設計框架；**劇情／章節 runtime 未做，EA 不做**（見 `docs/versioning.md`）。
- 用 Godot **4.7** 打開本目錄的 `project.godot`（主機 middleware 對齊政策見 `docs/alpha/godot-middleware-pin.md`）
- 版控：`docs/versioning.md`
- 技術债清單：`docs/archive/alpha/tech-review-v0.1.md`
- 匯出預設：`export_presets.cfg` — Web → `docs/play/`；Windows／Linux（Steam 候選）→ repo `build/`（說明：`docs/alpha/export-presets.md`）
- **字串表：** `locale/strings.csv`＋Autoload `Loc`（`docs/alpha/i18n.md`）
- **存檔：** `user://save.json`（`game_state.SAVE_VERSION`）。關店結算後、準備回合按「開始營業」時各寫一次；啟動時自動讀取。準備選單可「清除存檔並重選劇本」。
- **輸入：** Autoload `Controls` 註冊 InputMap（`move_*`／`interact`／`cancel`／`dash`／`skill`／`bag_menu`／`carry_menu`／`ult`／`rotate`…）。預設 Xbox↔鍵盤：A/H、B/J、X/Space、Y/U、LB/Y、RB/I、LT+RT/K；三環短按開。詳見 `docs/systemdesign/control.md`。
- **音效（Alpha）：** Autoload `SfxBus` + `audio/sfx/*.wav`（程序佔位；表見 `docs/systemdesign/soundeffects.md`）。再生：`python3 tools/gen_alpha_sfx.py`。測試頁：準備選單「音效測試」（`TEST_TOOLS`）或 `scenes/sfx_test.tscn`。

**活線試玩：** https://bzkit1983.github.io/imdoing/play/  
Alpha v0.1 試玩（不動）：https://bzkit1983.github.io/imdoing/play-alpha-v01/

**角色動畫：** `python3 tools/voxel_character_anims.py` → `art/sprites/*_{anim}_{facing}_{frame}.png`（說明：`docs/alpha/animation-v1.0.md`；待辦：`docs/alpha/animation-pending.md`）  
**高解析升模（計劃）：** 人物包絡 **90×40×130**（舊 100×40×130 已廢；畫面格不變）；見 `docs/alpha/voxel-hires-scale-plan.md`。現行店內仍是低解析 12×10×20。
