#!/usr/bin/env bash
# Validate and render everything before creating remote resources.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
BOARD="$HERE/../../project-board/scripts"
if [[ $# != 2 || $1 != --config ]]; then
  echo "Usage: bootstrap.sh --config config.json" >&2
  exit 1
fi
for tool in jq gh python3 git; do command -v "$tool" >/dev/null; done
gh auth status
gh project list --owner @me --limit 1 --format json >/dev/null

config="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
repo=$(jq -er '.repo_name | select(test("^[a-zA-Z0-9][a-zA-Z0-9._-]{0,99}$"))' "$config")
if [[ -e "$repo" || -L "$repo" ]]; then
  echo "Destination already exists. Resume the existing checkout." >&2
  exit 1
fi
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
(cd "$stage" && "$HERE/scaffold_files.sh" --config "$config")

"$HERE/create_repo.sh" --config "$config"
cd "$repo"
cp -R "$stage/." .
"$BOARD/create_labels.sh" --config "$config"
"$BOARD/create_project_board.sh"
git add .gitignore .github .claude/settings.json AGENTS.md CLAUDE.md PRODUCT.md SETUP.md
git commit -m "chore: bootstrap repository process files"
git push --set-upstream origin HEAD
gh repo view --json url -q .url
cat SETUP.md
