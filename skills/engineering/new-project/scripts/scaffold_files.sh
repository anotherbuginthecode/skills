#!/usr/bin/env bash
# Render into an empty staging directory, or resume inside the new repo.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ASSETS="$HERE/../assets"
if [[ $# != 2 || $1 != --config ]]; then
  echo "Usage: scaffold_files.sh --config config.json" >&2
  exit 1
fi
labels=$("$HERE/../../project-board/scripts/create_labels.sh" --config "$2" --preview)
areas=$(jq -r 'map(.name | select(startswith("area:"))) | join("|")' <<<"$labels")
name=$(jq -er '.repo_name' "$2")
description=$(jq -er '.project_description // .description | select(type=="string" and length > 0)' "$2")
roles=$(python3 "$HERE/generate_setup_md.py" --config "$2" SETUP.md)
review=$(jq -er '.review' <<<"$roles")
delivery=$(jq -r '.task_to_pr // ""' <<<"$roles")

mkdir -p .github/ISSUE_TEMPLATE .claude
cp "$ASSETS/gitignore" .gitignore
cp "$ASSETS/ISSUE_TEMPLATE/task.md" .github/ISSUE_TEMPLATE/task.md
cp "$ASSETS/settings.json.template" .claude/settings.json
printf '@AGENTS.md\n' > CLAUDE.md

python3 "$HERE/render_template.py" "$ASSETS/AGENTS.md.template" AGENTS.md \
  "PROJECT_NAME=$name" "PROJECT_DESCRIPTION=$description" "AREA_LABELS=$areas" \
  "REVIEW_SKILL=$review" "TASK_TO_PR=$(jq -r 'has("task_to_pr")' <<<"$roles")" "TASK_TO_PR_SKILL=$delivery"
python3 "$HERE/render_template.py" "$ASSETS/pull_request_template.md.template" .github/pull_request_template.md \
  "REVIEW_SKILL=$review"
python3 "$HERE/render_template.py" "$ASSETS/PRODUCT.md.template" PRODUCT.md "PROJECT_NAME=$name"
