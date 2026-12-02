#!/usr/bin/env bash
# pre-commit.sh: run by the git pre-commit hook. Blocks the commit when:
#   - a staged path is client material (inputs/, work/, redact.txt, pseudonyms, project.local.yaml)
#   - a staged case study or portfolio file fails check-output.pl
# The staged content is checked, not the working copy.
# Usage: pre-commit.sh <workspace>
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

ws="$(abs_dir "${1:-.}")" || exit 1
top="$(git -C "$ws" rev-parse --show-toplevel)"
prefix="${ws#"$top"}"; prefix="${prefix#/}"; [[ -n "$prefix" ]] && prefix="$prefix/"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fail=0

# Run check-output.pl on a staged copy, printing findings with the repository path.
check_staged() {
  local path="$1" rel="$2"; shift 2
  mkdir -p "$tmp/$(dirname "$rel")"
  git -C "$top" show ":$path" > "$tmp/$rel"
  (cd "$ws" && "$here/check-output.pl" "$@" "$tmp/$rel") 2>&1 | sed "s#$tmp/##g"
  [[ ${PIPESTATUS[0]} -eq 0 ]] || fail=1
}

while IFS= read -r -d '' path; do
  case "$path" in
    */inputs/*|inputs/*|*/work/*|work/*|*redact.txt|*pseudonyms.tsv|*pseudonyms.yaml|*project.local.yaml)
      bad "client material staged: $path"; fail=1; continue ;;
  esac
  rel="${path#"$prefix"}"
  [[ "$rel" == "$path" && -n "$prefix" ]] && continue      # outside the workspace
  case "$rel" in
    projects/*/out/*.md)
      slug="${rel#projects/}"; slug="${slug%%/*}"
      check_staged "$path" "$rel" --project "projects/$slug" ;;
    portfolio/*.md)
      args=()
      for d in "$ws"/projects/*/; do [[ -d "$d" ]] && args+=(--project "${d%/}"); done
      if [[ ${#args[@]} -eq 0 ]]; then bad "no projects to check $rel against"; fail=1; continue; fi
      check_staged "$path" "$rel" "${args[@]}" --max-words 500 ;;
  esac
done < <(git -C "$top" diff --cached --name-only --diff-filter=ACMR -z)

if [[ $fail -ne 0 ]]; then
  echo "fde-journal: commit blocked. Unstage client material and fix the findings above." >&2
  exit 1
fi
exit 0
