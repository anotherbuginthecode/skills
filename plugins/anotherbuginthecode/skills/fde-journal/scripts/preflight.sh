#!/usr/bin/env bash
# preflight.sh: checks that must pass before a sub-command touches client material.
# Usage: preflight.sh <workspace> analyze|write <slug>
#        preflight.sh <workspace> portfolio
#        preflight.sh <workspace> deps
# Prints one OK/WARN/FAIL line per check. Exit 1 if any FAIL. Reads only; changes nothing.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

usage() { echo "usage: $0 <workspace> analyze|write <slug> | portfolio | deps" >&2; exit 2; }
[[ $# -ge 2 ]] || usage
ws="$(abs_dir "$1")" || { bad "workspace not found: $1"; exit 1; }
phase="$2"; slug="${3:-}"
fail=0

check_deps() {
  if perl -MUnicode::Normalize -e1 2>/dev/null; then ok "perl with Unicode::Normalize"
  else bad "perl with the core module Unicode::Normalize is required by the redaction check"; fail=1; fi
  if command -v git >/dev/null 2>&1; then ok "git"
  else bad "git is required to read repositories"; fail=1; fi
  command -v pdftotext >/dev/null 2>&1 && ok "pdftotext (PDF documents)" \
    || warn "pdftotext missing: PDF documents will be skipped (it ships with poppler)"
  command -v pandoc >/dev/null 2>&1 && ok "pandoc (docx and other documents)" \
    || warn "pandoc missing: .docx documents will be skipped"
  python3 -c 'import pptx' >/dev/null 2>&1 && ok "python-pptx (slides)" \
    || warn "python-pptx missing: .pptx slides will be skipped"
}

check_ignored() {
  local s="$1"
  if ! in_git_repo "$ws"; then
    warn "workspace is not a git repository: make sure you never copy work/ or inputs/ somewhere public"
    return
  fi
  local probe miss=0
  for probe in "projects/$s/work/x" "projects/$s/inputs/x" "projects/$s/redact.txt" \
               "projects/$s/project.local.yaml" "projects/$s/work/pseudonyms.tsv"; do
    if ! git_ignores "$ws" "$probe"; then
      bad "git does not ignore $probe: run init to restore the .gitignore block"; fail=1; miss=1
    fi
  done
  [[ $miss -eq 0 ]] && ok "git ignores the project's private files"
}

[[ -f "$ws/fde-journal.yaml" ]] && ok "fde-journal.yaml" || { bad "no fde-journal.yaml: run init first"; fail=1; }

case "$phase" in
  deps)
    check_deps ;;
  analyze|write)
    [[ -n "$slug" ]] || usage
    if ! valid_slug "$slug"; then bad "invalid slug '$slug'"; exit 1; fi
    p="$ws/projects/$slug"
    [[ -d "$p" ]] || { bad "projects/$slug does not exist: run init $slug"; exit 1; }
    [[ -f "$p/project.local.yaml" ]] && ok "project.local.yaml" || { bad "missing projects/$slug/project.local.yaml"; fail=1; }
    if [[ -f "$p/redact.txt" ]] && grep -qvE '^[[:space:]]*(#|$)' "$p/redact.txt"; then ok "redact.txt has terms"
    else bad "projects/$slug/redact.txt is missing or has no terms"; fail=1; fi
    if [[ "$phase" == write ]]; then
      if [[ -s "$p/work/answers.md" ]] && grep -q '[^[:space:]]' "$p/work/answers.md"; then ok "work/answers.md"
      else bad "work/answers.md is missing or empty: answer work/questions.md first"; fail=1; fi
    fi
    check_ignored "$slug"
    check_deps ;;
  portfolio)
    n=0
    for f in "$ws"/projects/*/out/case-study.md; do [[ -f "$f" ]] && n=$((n + 1)); done
    if [[ $n -ge 2 ]]; then ok "$n case studies found"; else bad "the portfolio needs at least 2 case studies, found $n"; fail=1; fi
    check_deps ;;
  *) usage ;;
esac
exit $fail
