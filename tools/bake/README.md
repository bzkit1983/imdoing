# 烘焙輔助腳本

配合 repo 裡已有的 `tools/voxel_rig_bake.py` 使用：產生 `rig.json`、分件預覽、遊戲比例並排、動作表。

這些腳本剛放進 repo，路徑已改成相對 repo 根目錄或命令列／環境變數；尚未從這個位置完整試跑，第一次實際跑會用下一個新角色來驗證。

## 依賴

與 voxkit 相同的 Python 套件，另加 repo 既有的 `tools/voxel_rig_bake.py`、`tools/voxel_sprites.py`：

```bash
python3 -m pip install numpy pillow scipy
```

中文標籤需要系統有 Noto CJK 字型（`/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`）；沒有就改用 Pillow 內建字型。

Godot 不在 repo。headless 匯入或跑測試時設 `GODOT`（與 `tools/_godot_headless.py`、`tools/run_godot_checks.py` 相同）。例如：

```bash
export GODOT=/path/to/Godot_v4.7.2-stable_linux.x86_64
$GODOT --headless --path godot/game --import
```

未設 `GODOT` 時，現有工具會依序找 `/tmp/godot-setup/Godot_v4.7.2-stable_linux.x86_64`、`godot` 在 PATH 裡的位置。

## 指令

在 **repo 根目錄**（或烘焙用的 worktree 根目錄）執行：

```bash
# 由手選切線產生 <id>.rig.json（預設寫到 --out 或 $BAKE_OUT，沒設則為 out/bake）
python3 tools/bake/gen_rigs.py <id> --out out/bake
python3 tools/bake/gen_rigs.py --all --out out/bake
# 確認無誤後才寫回正式 rig 目錄
python3 tools/bake/gen_rigs.py <id> --write-in-place

# 分件色塊圖、八向靜態、動作預覽（輸出目錄預設目前目錄，或 $BAKE_OUT / --out）
python3 tools/bake/preview.py <id> parts --out out/bake
python3 tools/bake/preview.py <id> views --out out/bake
python3 tools/bake/preview.py <id> anim idle,walk,fight --out out/bake

# 從已烘焙精靈做遊戲比例並排（k=面向）
python3 tools/bake/lineup.py 0 out/bake/lineup_k0.png
python3 tools/bake/lineup.py 2 out/bake/lineup_k2.png

# 從已烘焙精靈做動作表
python3 tools/bake/contact.py <id> out/bake/contact_<id>.png

# 從 rig 即時渲染動作表（尚未烘焙時用）
python3 tools/bake/sheet2.py <id> 0 idle,walk,fight 3 --out out/bake

# 一次產出多個角色的分件圖並疊成 all_parts.png
BAKE_OUT=out/bake bash tools/bake/parts_all.sh <id> [<id2> ...]
```

環境變數（都可選，有對應的命令列旗標時以旗標為準）：

| 變數 | 用途 | 預設 |
|---|---|---|
| `RIG_DIR` | `gen_rigs.py` 讀取來源 `.vox` 的目錄；加 `--write-in-place` 時也是 `.rig.json` 的寫入位置 | `godot/game/art/src/rig` |
| `RIG_OVERRIDES` | `gen_rigs.py` 覆寫檔 | `tools/bake/rig_overrides.json` |
| `SPRITES_DIR` | 已烘焙精靈與 `anchors.json` | `godot/game/art/sprites` |
| `BAKE_OUT` | `gen_rigs.py` 與預覽圖的輸出目錄（未加 `--write-in-place` 時） | `gen_rigs.py` 為 `out/bake`；其他預覽腳本為目前工作目錄 |
| `PYTHON` | `parts_all.sh` 使用的解譯器 | `python3` |
| `GODOT` | Godot 可執行檔 | 見上文 |

正式烘焙本身仍用：

```bash
python3 tools/voxel_rig_bake.py <id> [<id2> ...] --jobs 8
```

同一時間只跑一個烘焙 process。PR 描述可參考 `pr_body.example.md`（佔位符範本，開新 PR 時換成這一次的數字與連結）。完整流程見 `agents/skills/imdoing-char-rig/SKILL.md` 與 `imdoing-char-bake/SKILL.md`。
