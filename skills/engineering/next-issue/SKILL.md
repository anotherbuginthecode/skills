---
name: next-issue
description: "Deliver or resume one GitHub issue through a tested, independently reviewed PR. Explicit invocation permits squash merge for auto issues unless --no-merge is set."
disable-model-invocation: true
user-invocable: true
argument-hint: "[area | #issue] [--resume] [--no-merge]"
---

# Next issue

Run only on explicit invocation. Read AGENTS.md. Require next-issue enabled, an independent reviewer, board access, a clean worktree and healthy default branch CI. Wait up to ten minutes on pending checks. Missing CI requires explicit policy allowing local proof. Block on unknowns or invalid arguments.

## Select one

- Default to all areas. Filter by an existing `area:<name>` when supplied. A single `#N` targets only that open board issue. Never substitute another. Reject multiple targets and unknown flags before writes.
- Resume In Review, In Progress or approved plan holds first. Otherwise take a ready Todo. Break ties by lowest number. `--resume` excludes Todo even for an explicit target.
- Require one area and one autonomy label and all numbered prerequisites Done and merged. Block on ambiguity or cycles. Escalate sensitive work per policy. Never downgrade.
- Skip work claimed by others. Respect `needs-human` and Needs human. Check [supervision](references/supervised.md) for plan holds and before supervised work. Recheck ownership and status when claiming work.

## Deliver

Follow [delivery](references/delivery.md) for this issue only. On success for supervised or `--no-merge` work, including resumes, post proof ending `Ready to merge` on the issue, leave the PR open and hold for human merge. Only eligible auto issues proceed to [merge](references/merge.md).

Holds set Needs human and `needs-human`. Report issue, PR, proof, verdict, CI and next action. Use exactly one of these final lines.

- `LOOP_STATUS: DONE` after verified merge
- `LOOP_STATUS: EMPTY` for no matching work
- `LOOP_STATUS: NEEDS_HUMAN` for human holds
- `LOOP_STATUS: BLOCKED` for failed checks, pending dependencies, invalid targets or unavailable proof
