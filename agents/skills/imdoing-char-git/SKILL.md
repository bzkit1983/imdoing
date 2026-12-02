---
name: imdoing-char-git
description: >-
  imdoing 角色美術工作的 git／PR 規則：設計圖和文件直推 main、VOX／GLB／烘焙／遊戲程式走 PR 待審、
  合併只在 Jackson 明確說之後、不 force-push、不碰髒的主 clone、PR 描述 403 時改用連接器。
  任何角色美術步驟要 commit、push、開 PR、更新 PR 或合併前都要讀。
---

# 步驟 7：Git／PR 規則（每一步都適用）

## 什麼走哪條路

| 內容 | 去向 | 依據 |
|---|---|---|
| 設計圖、預覽圖、`docs/` 文件、檢查圖說明 | **直接 push 到 main** | t55u「所有設計圖做好就可以直接放到 REPO」 |
| `.vox` 來源模型 | **PR**，標「請勿合併，待審」 | t59u 准放進 repo，但要他審 |
| rig.json、烘焙精靈、`.import`、catalog、`.gd`、`tools/*.py` | **PR**，標「請勿合併，待審」 | 合併權在 Jackson |
| 角色 GLB 來源、`tools/glbkit/`、GLB 烘焙精靈、Look／locale | **PR**，標「請勿合併，待審」 | 與 VOX／烘焙相同；預覽 id 不覆蓋現役 |

## 鐵律

1. **永不自行合併。** 只有 Jackson 在聊天中明確說「合併 #N」「#N 可以合拼」「把 182 和 183 合拼」才合併，而且只合併他點名的。收貨≠合併；「等學生修好才一起合併」就要等。
2. **永不 force-push。** 更新 PR 一律普通 push；需要追 main 時 merge `origin/main`，不 rebase 已推的分支。
3. **不碰有未提交改動的主 clone 工作目錄**（此 bot 上是 `/workspace/imdoing`）。只在那裡 `git fetch`／`git worktree add`。其他機器用各自的乾淨 clone／worktree。
4. 不要把現役來源（如 `player_alt3.vox`）在 PR 裡覆蓋，除非他同意取代。
5. Cloud agent 只用在他點名的 issue；美術工作自己做。

## 文件／設計圖直推 main

```bash
git fetch origin
git worktree add /tmp/imdoing-docs origin/main          # 已存在就：cd /tmp/imdoing-docs && git checkout --detach origin/main
cd /tmp/imdoing-docs
# 放圖、改 README／npc_design_notes.md
git add docs/concepts/elite-apose/
git commit -m "新增〈角色〉窄 A-pose 設計圖"
git push origin HEAD:main
```
push 被拒（main 前進了）→ `git fetch && git rebase origin/main`（只 rebase 這個還沒推的 commit），再 push。不要 `--force`。

## VOX／烘焙 PR

```bash
git fetch origin
git worktree add /path/to/wt-<topic> -b art/<topic> origin/main
cd /path/to/wt-<topic>
# 放檔案、跑測試（python3 tools/run_ci_static.py）
git add <只加相關檔案>
git commit -m "〈中文說明〉"
git push -u origin art/<topic>
gh pr create --base main --head art/<topic> --title "〈中文標題〉（待審）" --body-file /tmp/pr_body.md
```
分支命名照過往：`art/player-alt3-remake`（#182）、`art/elite-clerk-vox`（#183）、`art/rig-bake-elites-student`（#184）。

**PR 描述第一行固定**：`**請勿合併，待審**（Jackson 審核後才合併）`
內容：結果圖（用 `https://github.com/bzkit1983/imdoing/raw/<sha>/...` 嵌圖）、各角色數字（格子、體素、色差）、改了什麼、沒動什麼、回歸結果、測試結果、已知限制。

## 更新 PR

- 修完普通 push 到同一分支；PR 描述同步更新（最新 commit、最新數字、最新檢查圖）。
- `gh pr edit` 用 GH_TOKEN 會 403（不能 updatePullRequest）→ 改用 cursor-github 連接器的 `update_pull_request`。子代理做不到就把描述草稿交回主代理。
- 另一個 PR 合併後產生衝突（例如 #181 合併後 #182 的 `appearance.md`）：merge `origin/main` 進分支，手動解衝突，保留兩邊的內容，普通 push。

## 合併（只在明確同意後）

```bash
gh pr merge <N> --merge --subject "Merge PR #<N>: 〈中文說明〉（Jackson 已同意合併）"
```
- 合併前先確認該 PR 可合併（mergeable），並核對當時的 head SHA；CI 的 G1（tools static）與 Q1（godot headless）要已通過。
- 用 merge commit，並傳入 head SHA（例如 `gh pr merge <N> --merge --match-head-commit <sha>`），不要 squash（過往 #181–#184、#211–#213 都是 merge commit）。
- 合併多個 PR 時，先確認每個都 mergeable；有衝突先解再合。
- 合併後回報合併 commit 連結，並說明哪些後續步驟（取代現役、bake）還要等他。
- 他要求的後續事項開成 issue（例如 #185–#189），註明何時處理。

## 收尾

- 移除用完的 worktree：`git worktree remove /path/to/wt-<topic>`（確認已 push）。
- 在 PR 描述（以及可選的本地進度筆記）記 commit／PR／是否合併。
