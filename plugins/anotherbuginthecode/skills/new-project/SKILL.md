---
name: new-project
description: "Bootstrap a new GitHub repository with policy, templates, labels and a linked Projects v2 board. Explicit use only."
disable-model-invocation: true
user-invocable: true
argument-hint: "[repo name, short description]"
---

# New project

For an existing repository use project-board. Work from the intended parent directory. Resolve scripts from this skill’s installed directory. Keep the sibling project-board skill installed.

1. Establish a personal repository name, short description and visibility (private by default). Ask only for missing details. Use the project’s actual work domains to propose `area:*` labels.
2. Offer the bundled independent reviewer and task-to-pr delivery roles. The reviewer is required. Disabling delivery prevents next-issue runs. For global installs or other providers read [role options](references/roles.md).
3. Write a temporary JSON config outside the destination. Supply only overrides beyond this example.

```json
{
  "repo_name": "example",
  "description": "Reconcile payment events.",
  "labels": [
    {"name":"area:payments","color":"5319E7","description":"Payment processing"}
  ]
}
```

4. Run `<project-board-dir>/scripts/create_labels.sh --config <file> --preview` for the full list including required labels. Confirm repository, visibility, roles and labels before creating anything. Check Git, authenticated gh with repo and project access, jq and Python 3.9+.
5. Run `<new-project-dir>/scripts/bootstrap.sh --config <file>` once. It stages templates, creates and clones the repo, creates labels and a linked board, then commits and pushes. The board is included. Do not start a second board setup.
6. On partial failure report the last completed step and links. Preserve created resources. Resume only missing steps from the checkout using the same config and sibling board scripts. Never repeat repo creation or overwrite edited files.

Return repo and board links, one-time installation steps from SETUP.md and remaining prerequisites. Explain that CI must be configured before autonomous merge. Do not claim CI was installed.
