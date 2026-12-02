#!/usr/bin/env bash
# install-hook.sh: install the fde-journal git pre-commit hook.
# Usage: install-hook.sh <workspace>
# Run it only after the user has said yes. It writes one file: the repository's
# pre-commit hook. It refuses to replace a hook it did not write.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
. "$here/lib.sh"

[[ $# -eq 1 ]] || { echo "usage: $0 <workspace>" >&2; exit 2; }
ws="$(abs_dir "$1")" || { bad "workspace not found: $1"; exit 1; }
in_git_repo "$ws" || { bad "workspace is not a git repository: run 'git init' first"; exit 1; }
[[ -x "$ws/.fde-journal/bin/pre-commit.sh" ]] || { bad "run init first"; exit 1; }

hooks="$(git -C "$ws" rev-parse --git-path hooks)"
[[ "$hooks" = /* ]] || hooks="$(git -C "$ws" rev-parse --show-toplevel)/$hooks"
mkdir -p "$hooks"
hook="$hooks/pre-commit"

if [[ -e "$hook" ]] && ! grep -q 'fde-journal pre-commit' "$hook"; then
  bad "a pre-commit hook already exists at $hook and was not written by fde-journal."
  echo "      To chain it, add this line to that hook:"
  echo "      \"$ws/.fde-journal/bin/pre-commit.sh\" \"$ws\" || exit 1"
  exit 1
fi

cat > "$hook" <<EOF
#!/usr/bin/env bash
# fde-journal pre-commit: blocks client material and unchecked case studies.
# Installed by install-hook.sh. Remove this file to uninstall.
exec "$ws/.fde-journal/bin/pre-commit.sh" "$ws"
EOF
chmod +x "$hook"
ok "pre-commit hook installed at $hook"
