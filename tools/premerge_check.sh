#!/usr/bin/env bash
# Pre-merge check: trial-merge origin/main into a branch in a temp worktree, list conflicts, run static CI.
# Usage: tools/premerge_check.sh <branch|pr-number|origin/branch>   (default: current branch)
set -u
REPO="$(git rev-parse --show-toplevel)"
ARG="${1:-HEAD}"
git -C "$REPO" fetch origin --quiet || { echo "fetch failed"; exit 2; }
if [[ "$ARG" =~ ^[0-9]+$ ]]; then
  git -C "$REPO" fetch origin "pull/$ARG/head" --quiet || { echo "cannot fetch PR $ARG"; exit 2; }
  REF=FETCH_HEAD
elif git -C "$REPO" rev-parse --verify --quiet "origin/$ARG" >/dev/null; then REF="origin/$ARG"
else REF="$ARG"; fi
SHA="$(git -C "$REPO" rev-parse "$REF")" || exit 2
TMP="$(mktemp -d)"; WT="$TMP/wt"
cleanup() { git -C "$REPO" worktree remove --force "$WT" >/dev/null 2>&1; rm -rf "$TMP"; }
trap cleanup EXIT
git -C "$REPO" worktree add --detach "$WT" "$SHA" --quiet || exit 2
echo "branch head: ${SHA:0:8}  vs origin/main: $(git -C "$REPO" rev-parse --short origin/main)"
cd "$WT"
if git merge --no-commit --no-ff origin/main >/dev/null 2>&1; then
  echo "MERGE: clean"
else
  echo "MERGE: CONFLICT in:"
  git diff --name-only --diff-filter=U | sed 's/^/  - /'
  exit 1
fi
echo "==> tools/run_ci_static.py"
python3 tools/run_ci_static.py
