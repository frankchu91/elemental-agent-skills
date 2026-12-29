#!/usr/bin/env bash
# Install the three elemental skills into an agent's skills directory.
# Each installed skill gets its own copy of the checker at scripts/elemental.py.
# Usage:
#   bash scripts/install.sh claude|codex|agents [--project /path/to/project]
set -euo pipefail

usage() {
  echo "Usage: bash $0 claude|codex|agents [--project /path/to/project]" >&2
  exit 1
}

target="${1:-}"
case "$target" in
  claude) rel=".claude/skills" ;;
  codex)  rel=".codex/skills" ;;
  agents) rel=".agents/skills" ;;
  *) usage ;;
esac
shift

project=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { echo "--project needs a path" >&2; usage; }
      project="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      ;;
  esac
done

if [[ -n "$project" ]]; then
  [[ -d "$project" ]] || { echo "Not a directory: $project" >&2; exit 1; }
  dest="$project/$rel"
else
  dest="$HOME/$rel"
fi

root="$(cd "$(dirname "$0")/.." && pwd)"

mkdir -p "$dest"
for skill in design-principles project-goals empirical-research; do
  rm -rf "${dest:?}/$skill"
  cp -R "$root/skills/$skill" "$dest/$skill"
  mkdir -p "$dest/$skill/scripts"
  cp "$root/tools/elemental.py" "$dest/$skill/scripts/elemental.py"
  echo "installed $skill -> $dest/$skill"
done

echo "Done. Restart your agent session to pick up the new skills."
echo "Checker: python3 $dest/project-goals/scripts/elemental.py check /path/to/project"
