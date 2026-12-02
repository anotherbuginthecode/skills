# lib.sh: helpers shared by the fde-journal scripts. Sourced, never executed.
# Bash 3.2 compatible (the default on macOS).

SLUG_RE='^[a-z0-9][a-z0-9-]{1,40}$'

valid_slug() {
  [[ "$1" =~ $SLUG_RE ]]
}

# Print an absolute path for an existing directory.
abs_dir() {
  (cd "$1" 2>/dev/null && pwd -P)
}

ok()   { printf 'OK    %s\n' "$*"; }
warn() { printf 'WARN  %s\n' "$*"; }
bad()  { printf 'FAIL  %s\n' "$*"; }

in_git_repo() {
  git -C "$1" rev-parse --is-inside-work-tree >/dev/null 2>&1
}

# True when git ignores the given path (relative to the workspace).
git_ignores() {
  local ws="$1" path="$2"
  git -C "$ws" check-ignore -q --no-index -- "$path" 2>/dev/null
}
