#!/usr/bin/env bash
# init-project.sh: create the folder for one project inside a workspace.
# Usage: init-project.sh <workspace> <slug>
#
# Creates projects/<slug>/ with inputs/, work/, out/ and the two config files
# from the templates. Never overwrites an existing file. Writes only inside the workspace.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

[[ $# -eq 2 ]] || { echo "usage: $0 <workspace> <slug>" >&2; exit 2; }
ws="$(abs_dir "$1")" || { bad "workspace not found: $1"; exit 1; }
slug="$2"
valid_slug "$slug" || { bad "invalid slug '$slug': use lowercase letters, digits and hyphens (2 to 41 characters)"; exit 1; }
[[ -f "$ws/fde-journal.yaml" ]] || { bad "no fde-journal.yaml in $ws: run init first"; exit 1; }

assets="$here/../assets"
p="$ws/projects/$slug"
mkdir -p "$p/inputs/repo" "$p/inputs/proposal" "$p/inputs/annex" "$p/inputs/extras" "$p/work" "$p/out"

if [[ -f "$p/project.local.yaml" ]]; then
  ok "projects/$slug/project.local.yaml already exists, left untouched"
else
  sed "s/^slug: SLUG$/slug: $slug/" "$assets/project.local.example.yaml" > "$p/project.local.yaml"
  ok "projects/$slug/project.local.yaml created: fill it in"
fi
if [[ -f "$p/redact.txt" ]]; then
  ok "projects/$slug/redact.txt already exists, left untouched"
else
  cp "$assets/redact.example.txt" "$p/redact.txt"
  ok "projects/$slug/redact.txt created: list every sensitive term"
fi

if in_git_repo "$ws"; then
  for probe in "projects/$slug/work/x" "projects/$slug/inputs/x" "projects/$slug/redact.txt" "projects/$slug/project.local.yaml"; do
    git_ignores "$ws" "$probe" || { bad "git does not ignore $probe: run init again before adding material"; exit 1; }
  done
  ok "git ignores the project's private files"
fi
