---
name: imdoing-glb-intake
description: >-
  檢查 Jackson 提供的 imdoing 角色 GLB：有沒有 Armature／蒙皮權重、內建動畫、網格與貼圖，
  並決定走蒙皮路徑還是分件路徑。當他送來新 GLB、重新匯出、問「有沒有骨架／動畫」，
  或烘焙前要做收件報告時使用。關鍵字：intake、rig、骨架、蒙皮、skins、JOINTS。
---

# 步驟 1：收件並檢查 GLB

在 worktree 裡把檔案複製為 `godot/game/art/src/glb/<id>.glb`（先用新 id，不覆蓋現役模型）。不要把臨時檢查輸出提交進 repo。

## 必跑收件

```bash
python3 tools/glbkit/intake.py path/to/char.glb
```

報告會列出：檔案大小、產生器、節點／網格／材質／貼圖數、`skins`、`has_skeleton`、內建 `animations` 名稱、依名稱分組的網格。把它存下來，烘焙前後都要對得上。

## 怎樣才算「有可用的骨架」

只看檔名或對方說「已綁骨」不夠。第一版新主角匯出曾被標成已綁骨，但沒有 skin。必須同時成立：

1. `has_skeleton` 為 true，且 `skins` ≥ 1。
2. 網格 primitive 帶 `JOINTS`／`WEIGHTS`（或 Blender 裡有 Armature 修改器與 vertex groups）。
3. 理想情況：無權重頂點為 0，骨骼數與權重組一致。

若 `skins` 為 0，停下來請他重新匯出，不要用 Rigify 自動綁骨交差，也不要拆成假分件來「先烘一個看看」卻當成已綁骨成品。

有骨架但沒有內建動畫也可以烘焙：13 個動作全部在他的骨骼上自寫（見 `imdoing-glb-anim`）。有動畫也不代表都能用，要逐段看過再對應。

## 匯出清單（請他重導時用這份）

GLB **可以**在原生檔裡帶好 Armature 與蒙皮權重，烘焙時會直接用。請他：

- 把網格和 Armature **一起**匯出。
- 關閉 Apply Modifiers（不要在匯出時把骨架烤進網格，否則會變成沒有 rig 的靜態模型）。
- 若有動畫，一併嵌入；不成功也不妨，收件時會列出來。
- 拿掉未蒙皮的殘留物件（例如匯出時留下的 Icosphere）；烘焙腳本會丟掉未蒙皮多餘網格，但來源最好乾淨。

Blender 的自動綁骨是半自動：Rigify 加自動權重，之後仍要檢查權重與姿勢。Blender 有完整動畫工具（關鍵幀、IK、NLA），但沒有內建動作庫；遊戲要的 13 個動作要靠內建片段或自寫。

## 選擇路徑

| 收件結果 | 路徑 |
|---|---|
| 有 Armature 且有 JOINTS／WEIGHTS | 蒙皮。`blender_bake.py` 會自動走 `skinned.py`。記下骨骼命名（現況慣例是 Mixamo：`Hips`、`Spine`、`LeftArm`、`LeftForeArm`、`LeftUpLeg`、`LeftLeg`…）。若命名不同，要先對照 `skinned.py` 的 `BONES`，不要硬套。 |
| 只有分件網格、沒有可用蒙皮 | 分件。`parts.py` 依名稱分類。要有肩、肘、髖、膝可轉的關節；缺肘／膝時舉手會飛脫。 |
| 兩者都沒有 | 退回重導，或等他決定是否在 Blender 補綁（需他點頭）。 |

另外記錄：休息姿勢（是否 A-pose、腳底是否落地、面朝哪）、站立高度（公尺）、貼圖（張數與種類）、身上道具是否與設計圖一致（例如新主角設計圖／`player_remake` 是一支斜背球棒，GLB 曾是兩支交叉；先問，不要擅自改）。

## 交付收件結果

用短句告訴他：有沒有可用骨架、幾根骨、有幾段內建動畫、準備走哪條路徑、來源有沒有和設計圖明顯不符的地方。還沒烘焙就先問清楚的問題，不要藏到 PR 裡。
