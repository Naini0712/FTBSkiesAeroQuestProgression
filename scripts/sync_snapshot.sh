#!/usr/bin/env bash
set -euo pipefail
# Source directories must be supplied explicitly.
if [[ $# != 4 ]]; then
  echo "Usage: $0 REPO QUESTS PROGRESS TEAMS" >&2
  exit 2
fi
repo=$(realpath "$1")
shift
exec 9>"$repo/.git/snapshot-sync.lock"
flock -n 9 || exit 0
cd "$repo"
[[ $(git branch --show-current) == main ]]
[[ -z $(git status --porcelain) ]] || { echo "Working tree not clean" >&2; exit 1; }
git pull --ff-only origin main
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for kind in quests progress teams; do
  src=$(realpath "$1")
  shift
  [[ -d "$src" ]]
  mkdir -p "$tmp/$kind"
  rsync -a --include='*/' --include='*.snbt' --exclude='*' "$src/" "$tmp/$kind/"
  [[ -n $(find "$tmp/$kind" -type f -name '*.snbt' -print -quit) ]]
done
python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
from scripts.quest_loader import load_quests
from scripts.team_loader import load_teams
from scripts.progress_loader import load_progress
from scripts.analyze import analyze
root=Path(sys.argv[1])
chapters,quests=load_quests(root/'quests')
teams=load_teams(root/'teams')
progress=load_progress(root/'progress',quests)
assert chapters and quests and teams and progress
analyze(chapters,quests,teams,progress)
PY
for kind in quests progress teams; do
  rsync -a --delete "$tmp/$kind/" "data/$kind/"
done
git add -- data/quests data/progress data/teams
if ! git diff --cached --quiet; then
  git commit -m "Update quest snapshot $(date -u +%FT%TZ)"
fi
git push origin main
