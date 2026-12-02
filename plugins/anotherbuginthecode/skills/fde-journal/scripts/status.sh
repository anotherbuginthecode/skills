#!/usr/bin/env bash
# status.sh: where every project stands and what to run next.
# Usage: status.sh <workspace>
# Reads only; changes nothing.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

[[ $# -eq 1 ]] || { echo "usage: $0 <workspace>" >&2; exit 2; }
ws="$(abs_dir "$1")" || { bad "workspace not found: $1"; exit 1; }

echo "Workspace: $ws"
if [[ ! -f "$ws/fde-journal.yaml" ]]; then
  bad "not initialised: run init"
  exit 1
fi
grep -q '^# >>> fde-journal' "$ws/.gitignore" 2>/dev/null && ok ".gitignore block present" \
  || bad ".gitignore block missing: run init"
if in_git_repo "$ws"; then
  hooks="$(git -C "$ws" rev-parse --git-path hooks)"
  [[ "$hooks" = /* ]] || hooks="$(git -C "$ws" rev-parse --show-toplevel)/$hooks"
  if grep -q 'fde-journal pre-commit' "$hooks/pre-commit" 2>/dev/null; then ok "pre-commit hook installed"
  else warn "pre-commit hook not installed (optional, offered by init)"; fi
else
  warn "workspace is not a git repository"
fi

echo
printf '%-28s %-12s %s\n' "PROJECT" "PHASE" "NEXT"
found=0
for p in "$ws"/projects/*/; do
  [[ -d "$p" ]] || continue
  slug="$(basename "$p")"
  found=1
  if ! valid_slug "$slug"; then
    printf '%-28s %-12s %s\n' "$slug" "invalid" "rename the folder: lowercase letters, digits, hyphens"
    continue
  fi
  if [[ -f "$p/out/case-study.md" ]]; then phase="written";  next="review out/case-study.md, then commit it"
  elif [[ -f "$p/work/draft.md" ]]; then phase="drafted";  next="write $slug (draft not yet promoted)"
  elif [[ -f "$p/work/questions.md" && -s "$p/work/answers.md" ]]; then phase="answered"; next="write $slug"
  elif [[ -f "$p/work/questions.md" ]]; then phase="analyzed"; next="answer work/questions.md in work/answers.md"
  elif [[ -f "$p/project.local.yaml" ]] && grep -qvE '^[[:space:]]*(#|$)' "$p/redact.txt" 2>/dev/null; then
    phase="configured"; next="analyze $slug"
  else phase="new"; next="fill project.local.yaml and redact.txt"
  fi
  printf '%-28s %-12s %s\n' "$slug" "$phase" "$next"
done
[[ $found -eq 1 ]] || echo "(no projects yet: run init <slug>, or init demo to try the sample project)"

echo
echo "Tools:"
"$here/preflight.sh" "$ws" deps | grep -v 'fde-journal.yaml'
exit 0
