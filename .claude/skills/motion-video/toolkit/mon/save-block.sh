#!/usr/bin/env bash
# Save finished recording hours to an orphan git branch, one .tar.gz commit per hour (same layout as rec/dc-1118).
# usage: bash mon/save-block.sh RECDIR BRANCH
#   RECDIR holds bos/MMDD-HH/ (record-bos.py) and traffic/MMDD-HH/ (rec-traffic.py) hour folders.
#   Each hour becomes bos/MMDD-HH.tar.gz or traffic/MMDD-HH.tar.gz on BRANCH. Hours already on the branch are skipped,
#   so it is safe to run again after a failure. Run it only after both recorders for the block have finished.
set -euo pipefail
REC=$1; BR=$2; REPO=/home/user/Motion; WT=$REC/.save-wt
cd "$REPO"
if [ ! -d "$WT/.git" ] && [ ! -f "$WT/.git" ]; then
  rm -rf "$WT"
  if git fetch -q origin "$BR" 2>/dev/null; then git worktree add -q -f "$WT" FETCH_HEAD && git -C "$WT" checkout -q -B "$BR"
  else git worktree add -q --detach "$WT" && git -C "$WT" checkout -q --orphan "$BR" && git -C "$WT" rm -rq --cached . && git -C "$WT" clean -fdxq; fi
fi
cd "$WT"; git fetch -q origin "$BR" 2>/dev/null && git merge -q --ff-only FETCH_HEAD 2>/dev/null || true
n=0
for kind in bos traffic; do
  [ -d "$REC/$kind" ] || continue
  for h in "$REC/$kind"/[0-9][0-9][0-9][0-9]-[0-9][0-9]; do
    [ -d "$h" ] || continue; name=$(basename "$h"); out="$kind/$name.tar.gz"
    [ -f "$out" ] && continue
    mkdir -p "$kind"; tar -czf "$out" -C "$REC/$kind" "$name"
    git add "$out"; git commit -qm "Boston Christmas-week recording: $kind $name"; n=$((n+1))
    echo "saved $out $(du -h "$out" | cut -f1)"
  done
done
[ $n -eq 0 ] && { echo "nothing new to save"; exit 0; }
for i in 1 2 3 4; do git push -q -u origin "$BR" && { echo "pushed $n hour(s) to $BR"; exit 0; }; sleep $((2**i)); done
echo "PUSH FAILED: $n hour(s) committed locally in $WT, not pushed"; exit 1
