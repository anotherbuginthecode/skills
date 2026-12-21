---
name: project-board
description: "Set up labels and a GitHub Projects v2 board for an existing repository. Explicit use only."
disable-model-invocation: true
user-invocable: true
argument-hint: "[linked project URL]"
---

# Project board

Run from the target checkout. Resolve scripts relative to this installed skill. Check gh authentication and project access, jq and `gh repo view --json name,owner`. Stop on ambiguous targets.

1. Infer areas from actual code, manifests and deployment files. Reuse relevant existing labels. Write a temporary JSON config with additional areas only, for example `{"labels":[{"name":"area:api","color":"0075CA","description":"Public API"}]}`.
2. Run `<skill-dir>/scripts/create_labels.sh --config <file> --preview`. This includes docs, security, autonomy and human-hold labels. Confirm the full set and any updates to existing labels with the user.
3. Run `<skill-dir>/scripts/create_project_board.sh [linked-project-url]`. It reuses one open linked board, asks for a target if ambiguous, or creates one. On partial failure preserve the project and report the last step. Never create a replacement automatically.
4. Verify the selected board has Todo, In Progress, In Review, Needs human and Done. Report missing statuses or views on existing boards before proposing repairs. Never reset existing options. Run `<skill-dir>/scripts/create_labels.sh --config <file>` after confirmation.
5. Return the board URL, labels and any gaps. For autonomous delivery check AGENTS.md for compatible board conventions, next-issue, review, verify, approvers and CI. If missing, offer the relevant policy from the sibling new-project template, preserving existing instructions.
