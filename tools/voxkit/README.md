# voxkit

把定稿的窄 A-pose 設計圖建成角色 `.vox`，並渲染對照圖、跑暴露／色差檢查。

角色設定在 `characters/<id>.py`。設計圖預設讀 repo 裡的
`docs/concepts/elite-apose/<NN>_<id>_apose.jpg`；若要改用其他目錄，設環境變數
`VOXKIT_SHEET_ROOT`（絕對路徑，或相對 repo 根目錄）。

這些工具剛放進 repo，尚未從這個位置完整試跑；第一次實際跑會用下一個新角色來驗證。

## 依賴

Python 3.10 或以上，以及：

```bash
python3 -m pip install numpy pillow scipy
```

`verify` 的雙 parser 檢查還需要 `py-vox-io`（沒裝就跳過該項，其他檢查照常）：

```bash
python3 -m pip install py-vox-io
```

建議用虛擬環境，不要把套件裝進系統 Python。

## 指令

在 **repo 根目錄**執行：

```bash
# 建模＋渲染＋對照圖
python3 tools/voxkit/build.py <id> --out out/<id> --compose

# 雙 parser、暴露、正面色差
python3 tools/voxkit/verify.py <id> out/<id>

# 等同寫法
PYTHONPATH=tools python3 -m voxkit.build <id> --out out/<id> --compose
PYTHONPATH=tools python3 -m voxkit.verify <id> out/<id>
```

- `--out` 是輸出目錄。省略時寫到目前工作目錄下的 `./out/<id>/`。不要把試做輸出提交進 repo。
- `--norender` 只寫 `.vox`（回歸比對時用）。
- 一次只跑一個角色一個 process（pipeline 是模組全域狀態）。
- 現有角色 id：`yayoi`、`alan`、`sumi`、`griffin`、`nul`、`ran`、`mirror_you`、`kiko`、`student`（輸出檔名見各設定的 `NAME`／`VERSION`，例如彌生是 `yayoi_v4.vox`）。

完整流程、自檢標準與回歸步驟見 `agents/skills/imdoing-char-vox/SKILL.md`。
