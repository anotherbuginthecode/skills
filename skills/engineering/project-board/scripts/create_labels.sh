#!/usr/bin/env bash
# Expand the complete label set before issuing any writes.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
if [[ ${1:-} != --config || -z ${2:-} || $# -gt 3 || ( $# == 3 && $3 != --preview ) ]]; then
  echo "Usage: create_labels.sh --config config.json [--preview]" >&2
  exit 1
fi

labels=$(jq -e --slurpfile fixed "$HERE/../references/labels.json" '
  ($fixed[0] | map(.name)) as $required |
  (.labels // []) as $given |
  if ($given | unique_by(.name | ascii_downcase) | length) != ($given | length)
  then error("Duplicate label") else . end |
  if all($given[];
      (.name as $n | ($required | index($n)) != null or ($n | test("^area:[a-z0-9][a-z0-9._-]*$"))) and
      (.name | length <= 50) and (.color | test("^[a-fA-F0-9]{6}$")) and
      (.description | type == "string" and length > 0 and length <= 100))
  then ($fixed[0] + [$given[] | select(.name as $n | $required | index($n) == null)])
  else error("Invalid label name, color or description") end
' "$2")

if [[ ${3:-} == --preview ]]; then
  echo "$labels"
  exit 0
fi
jq -c '.[]' <<<"$labels" | while read -r label; do
  gh label create "$(jq -r '.name' <<<"$label")" --color "$(jq -r '.color' <<<"$label")" \
    --description "$(jq -r '.description' <<<"$label")" --force
done
