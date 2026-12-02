#!/usr/bin/env bash
# init-demo.sh: add the fictional demo project to an initialised workspace.
# Usage: init-demo.sh <workspace>
#
# Copies examples/demo/project/ into <workspace>/projects/demo/ without overwriting
# existing files, then builds the demo git repository into inputs/repo/freight-reader/.
# Writes only inside the workspace. No network.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

[[ $# -eq 1 ]] || { echo "usage: $0 <workspace>" >&2; exit 2; }
ws="$(abs_dir "$1")" || { bad "workspace not found: $1"; exit 1; }
[[ -f "$ws/fde-journal.yaml" ]] || { bad "no fde-journal.yaml in $ws: run init first"; exit 1; }

demo="$here/../examples/demo"
dest="$ws/projects/demo"
mkdir -p "$dest/inputs/repo" "$dest/inputs/extras" "$dest/work" "$dest/out"

# Copy the demo files one by one, never replacing a file the user already has.
(cd "$demo/project" && find . -type f) | while IFS= read -r f; do
  f="${f#./}"
  if [[ -e "$dest/$f" ]]; then
    warn "projects/demo/$f already exists, left untouched"
  else
    mkdir -p "$dest/$(dirname "$f")"
    cp "$demo/project/$f" "$dest/$f"
  fi
done
ok "demo files copied to projects/demo/"

repo="$dest/inputs/repo/freight-reader"
if [[ -d "$repo/.git" ]]; then
  ok "demo repository already exists, left untouched"
else
  bash "$demo/make-demo-repo.sh" "$repo"
fi

if in_git_repo "$ws"; then
  for probe in "projects/demo/work/answers.md" "projects/demo/inputs/x" "projects/demo/redact.txt"; do
    git_ignores "$ws" "$probe" || { bad "git does not ignore $probe: run init again"; exit 1; }
  done
  ok "git ignores the demo's private files"
fi
