#!/usr/bin/env bash
# init-workspace.sh: prepare a folder to hold fde-journal projects.
# Usage: init-workspace.sh <workspace>
#
# Creates projects/ and portfolio/, copies the skill's scripts and templates into
# <workspace>/.fde-journal/, adds the managed block to <workspace>/.gitignore and
# creates fde-journal.yaml from the template when it does not exist.
# Safe to run again: user files are never overwritten; tool copies are refreshed.
# Writes only inside <workspace>. No network, no installs.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

[[ $# -eq 1 ]] || { echo "usage: $0 <workspace>" >&2; exit 2; }
mkdir -p "$1"
ws="$(abs_dir "$1")"
skill="$(cd "$here/.." && pwd -P)"

mkdir -p "$ws/projects" "$ws/portfolio" "$ws/.fde-journal/bin" "$ws/.fde-journal/assets"

# Tool copies: refreshed on every run so a newer skill version updates them.
for f in check-output.pl banned-words.txt lib.sh preflight.sh status.sh \
         init-project.sh install-hook.sh pre-commit.sh; do
  cp "$skill/scripts/$f" "$ws/.fde-journal/bin/$f"
done
chmod +x "$ws/.fde-journal/bin/"*.sh "$ws/.fde-journal/bin/check-output.pl"
chmod -x "$ws/.fde-journal/bin/lib.sh"
for f in project.local.example.yaml redact.example.txt; do
  cp "$skill/assets/$f" "$ws/.fde-journal/assets/$f"
done
ok "scripts copied to .fde-journal/bin/"

if [[ -f "$ws/fde-journal.yaml" ]]; then
  ok "fde-journal.yaml already exists, left untouched"
else
  cp "$skill/assets/fde-journal.example.yaml" "$ws/fde-journal.yaml"
  ok "fde-journal.yaml created from the template"
fi

# Managed .gitignore block: replaced in place if present, appended otherwise.
begin='# >>> fde-journal (managed by init, do not edit inside) >>>'
end='# <<< fde-journal <<<'
gi="$ws/.gitignore"
touch "$gi"
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
awk -v b="$begin" -v e="$end" '
  $0 == b { skip = 1; next }
  $0 == e { skip = 0; next }
  !skip { print }
' "$gi" > "$tmp"
# Drop trailing blank lines left by a previous block, then append the current block.
awk 'NF { for (i = 0; i < blank; i++) print ""; blank = 0; print; next } { blank++ }' "$tmp" > "$gi"
{
  [[ -s "$gi" ]] && echo
  echo "$begin"
  cat "$skill/assets/gitignore.txt"
  echo "$end"
} >> "$gi"
ok ".gitignore block in place"

if in_git_repo "$ws"; then
  ok "workspace is inside a git repository"
else
  warn "workspace is not a git repository: nothing protects you from committing by hand later. Run 'git init' here if you plan to version the case studies."
fi
