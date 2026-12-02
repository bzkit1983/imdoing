# Voxel 高解析度升模計劃（畫面尺寸不變）

- **拍板：** 1A＝店內視覺身高／佔格大致不變；2＝角色＋傢俬／貨品全庫升 Magica 解析度  
- **不做（本輪）：** C 路線 3D rig／執行期 Skeleton3D；改技能身位公式  
- **活線：** `godot/game`

## 目標與凍結合約

| 凍結（不要為升模而改） | 變更（美術源＋烘圖） |
| --- | --- |
| `GameState.CELL = 64` 格點 | Magica 體素密度大幅提高 |
| 傢俬 footprint（tile 數） | `tile_voxels` 16 → **128**（×8） |
| `Tuning.BODY_LENGTH = 26`、技能半徑（×身位） | 人物包絡 **90×40×130**（設計師目標基準；腳 z=0、臉 +Y；舊草案 100×40×130 已廢） |
| 碰撞 26×26／22×22 | Bake 有效解析：令 `128 × PX_eff ≈ 64` |
| HUD `SkuIcons`（非 voxel） | 程序肢體區改為**比例化**或改交 Magica 幀包 |

```mermaid
flowchart LR
  hiRes["hi-res Magica .vox"]
  bake["bake PX_eff so tile stays 64px"]
  anchors["anchors fw/fh ~ old on-screen"]
  fit["furniture Vox.fit to CELL"]
  charScale["chars/goods display scale"]
  game["gameplay CELL and 身位 unchanged"]
  hiRes --> bake --> anchors
  anchors --> fit
  anchors --> charScale
  fit --> game
  charScale --> game
```

## 新 Magica 尺寸表（相對舊稿 ×8）

| 類 | 舊（約） | 新（約） |
| --- | --- | --- |
| 一格地板 | 16×16×? | **128×128** |
| 人物 | 12×10×20 | **90×40×130**（基準；可略偏；舊 100×40×130 已廢） |
| 乾貨架 2×1 | 32×16×18 | **256×128×144** |
| 補貨架等 | 按舊 footprint ×8 | 同比例 |
| 貨品／箱 | ~8³ | **~64³** 級 |

軸向不變：X 右、Y 前、Z 上；腳底 z=0；角色臉 +Y。

## 角色標準（美術基準）

| 項目 | 決定 |
| --- | --- |
| 基準模型 id | **`player_alt3`**（`godot/game/art/src/player_alt3.vox`） |
| 包絡 | **90 × 40 × 130**（已對齊） |
| 姿勢 | **A-pose**（手臂約 45° 下展；肢體不黏軀幹） |
| 腳／朝向 | z=0；臉 +Y |
| Look 皮膚 | 新增造型，**暫不**替換預設 `player`（待刀 1 樣張驗收） |
| T-pose 備份 | `tools/vox_backups/player_alt3_tpose.vox`；重跑 A-pose：`tools/repose_player_alt3_a_pose.py` |

後續玩家／NPC 高解稿須對齊此外框與 A-pose 習慣；程序肢體姿對高解改為按 `sx/90`（或停用改 Magica 幀包）。

## Bake／顯示策略（選定）

1. **世界：** 繼續 `CELL=64`；`tile_voxels=128`。  
2. **烘圖：** `PX_bake = 1`（整數像素），再 **nearest 縮到 `DISPLAY_SCALE = 0.5`**（因 128×0.5=64），或等價地在 `Vox.sprite`／`animated` 套 `scale *= 0.5` 且 anchors 寫「顯示用」fw/fh。  
   - 傢俬：維持 `_fit_body` → `Vox.fit` 進格點矩形（已自適應）。  
   - 角色／地上箱／多數 1:1 精靈：統一 display scale，使約 **90** 寬 → 螢幕約 **45px** 寬（近舊 48；必要時微調 `DISPLAY_SCALE`）。  
3. **不採用** 維持 `PX=4` 再 scale 0.12（PNG 過大、import 過重）。  
4. **Cartoon：** outline／posterize 在高解 bake 後、downscale 前做；或 downscale 後再 1px 墨線（擇一鎖死，避免雙重線）。

## 影響清單

### 高（必改）

| 區 | 路徑 | 要做 |
| --- | --- | --- |
| Bake | [`tools/voxel_sprites.py`](../../tools/voxel_sprites.py) | `PX`／tile 常數；anchors；可選 downscale |
| 動作 | [`tools/voxel_character_anims.py`](../../tools/voxel_character_anims.py) | 肢體區改 `sx/12` 比例，或高解角色**停用**程序姿、改 `art/src/anim/` |
| 模板 | [`tools/voxel_blockout.py`](../../tools/voxel_blockout.py) | 新尺寸脚手架（勿覆寫設計師 `.vox`） |
| Props | [`tools/voxel_alpha_props.py`](../../tools/voxel_alpha_props.py) | fill／dirt／fx 體積隨新單位 |
| 目錄 | [`godot/game/art/catalog.json`](../../godot/game/art/catalog.json) | `tile_voxels`、各 size |
| 執行期 | [`voxel_sprite.gd`](../../godot/game/scripts/voxel_sprite.gd) | `DISPLAY_SCALE` 或 fit 角色目標框 |
| 地板 | [`floor_tiles.gd`](../../godot/game/scripts/floor_tiles.gd) | 硬編碼 `TILE_AX/AY` → 改讀 anchors |
| 持箱 | [`box_stack.gd`](../../godot/game/scripts/box_stack.gd)、[`dropped_box.gd`](../../godot/game/scripts/dropped_box.gd) | 固定 32×28／0.65 scale 重校 |
| Look | [`prep_menu.gd`](../../godot/game/scripts/prep_menu.gd) | 預覽 `scale=2` 重校 |
| 美術源 | `art/src/**/*.vox` | 全庫重模或升採樣（角色＋傢俬＋貨） |
| 文件 | [`voxel-v0.1.md`](voxel-v0.1.md)、[`voxel-cartoon-shading.md`](voxel-cartoon-shading.md)、[`animation-v1.0.md`](animation-v1.0.md) | 改尺寸／px 敘述 |

### 中（抽樣重校偏移）

硬編碼 Y 偏移（crowd 氣泡、loading circle、shelf 貨圖、restock icon、float text 等）：若顯示身高仍近舊值，多數可不動；升模後目視抽樣再調。

### 低（刻意不動）

| 區 | 原因 |
| --- | --- |
| `CELL`、傢俬 footprint、開店檢查 | 世界合約 |
| `BODY_LENGTH`、skills／cannon／self_checkout 半徑 | 身位≠精靈高度 |
| `sku_icons.gd` HUD | 非 voxel |
| 傢俬 `_fit_body` 路徑 | 已 fit 到格 |

### 技能／設定／環境

- **技能：** 數值與距離不改；只驗「精靈變細緻後」瞄准／讀圖是否仍清楚。  
- **設定／存檔：** 無新欄位；舊存檔擺設仍合法。  
- **環境：** 地板／牆／門隨新 tile 重烘；縫線用 anchors 對齊。（註：活線 `floor_tile_0` 現役來源其後改為 `art/src/floor/floor_cream_v3`，見 `godot/game/art/src/floor/README.md`；`floor_tile.vox` 只作回退。1 格污物其後改為 64×64 佔地：`trash_can`／`trash_snack`／`trash_coffee` 平滑烘焙（高於 64px 往上延伸）＋`puddle`／`vomit` 64×64 v2 decal，舊 `trash.vox`／`puddle.vox`／`vomit.vox` 保留作回退。）  
- **多人：** 無協定變更（仍是同一套 PNG id）。

## 分刀實作

| 刀 | 內容 | 驗收 |
| --- | --- | --- |
| **0** | 本文件＋凍結合約寫入 `voxel-v0.1.md` 草案段；標準 id=`player_alt3` | 團隊同意 T=128、DISPLAY_SCALE | **已交** |
| **1** | Bake：`tile_voxels`、PX／downscale、anchors；用 **1 角色 + 1 貨架 + 1 地板** 樣張 | 格仍 64；角色寬≈舊；fit 貨架不爆格 | **已交**（`player_alt3` 顯示寬 45） |
| **2** | 肢體姿比例化或改幀包優先；`test_character_anims` | walk／idle 不裂肢 | **已交**（`sx/12` 比例；含 `player_alt3`） |
| **3** | Runtime：`voxel_sprite` scale、`floor_tiles`、box／Look | 店內走一圈無飄地板／巨箱 | **已交**（anchors／fit） |
| **4** | 美術全庫換稿（或工具升採樣占位）＋全量 rebake＋import | 合約測試綠 | **已交占位**（`voxel_upsample_hires.py`＋全量 rebake）；設計師精修仍待 |
| **5** | 文件與 cartoon「4px／voxel」敘述更新；偏移微調 | 簽核樣張 | **文件已交**；店內目視微調可續 |

## 風險

- **90×40×130** 與 tile×8 人物寬（96）接近但不強制相等 → 允許人物包絡獨立，只要 display 對齊舊螢幕寬。  
- 程序肢體姿在高解上易壞 → 高解角色以 Magica 幀為主。  
- PNG 量：PX=1 的 128 格仍大於舊 PX=4×16；需接受 import 變慢，禁止 PX=4 直出。  
- 勿對 `art/src` 跑會覆寫的 blockout 全量。

## 非目標

- 改碰撞／技能身位去「跟著精靈變高」  
- 執行期 3D  
- 只升玩家、傢俬維持舊 16（已否決；本計劃全庫）

# 補記：全解析 rig 烘焙角色（2026-11）

- 彌生、七位精英、學生重做預覽、一般店員基礎款來源（`clerk_base`）與現役四崗位（`clerk_cashier`／`clerk_restock`／`clerk_security`／`clerk_cleaner`，基礎款體型＋崗位改色）改用 `tools/voxel_rig_bake.py`：1 voxel＝1 貼圖像素，遊戲內以 `anchors.json` 的 `disp` 縮放。
- 全部共用 `disp` 0.542（約 120 高的角色 ≈ 65px），不逐一拉到同高，保留相對身高（NUL 約 49px、Ran 約 68px）。
- 舊 90×40×130 路線（`voxel_sprites.py`／`voxel_character_anims.py`）不變；未做全遊戲重新縮放。
