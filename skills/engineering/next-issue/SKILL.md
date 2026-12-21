---
name: next-issue
description: "Deliver one GitHub issue. Explicit invocation permits squash merge for auto issues unless --no-merge is set."
disable-model-invocation: true
user-invocable: true
argument-hint: "[area | #issue] [--resume] [--no-merge]"
---

# Next issue

Explicit invocation only. Read AGENTS.md. Require board access, enabled delivery, independent reviewer, clean worktree and healthy default branch CI. Missing CI requires explicit local proof policy. Wait at most ten minutes on pending checks.

## Select one

- Default to all areas, filter by area (e.g. `backend` selects `area:backend`), or target one open board issue `#N`. Reject invalid arguments before writes.
- Resume In Review, In Progress or approved plans first. `--resume` excludes Todo. Otherwise rank ready Todo by Priority (P0, P1, P2, unset). Use lowest issue number for ties or incompatible fields.
- Skip other workers’ claims, human holds and blocked dependencies. Check supervised plan holds for approval. Never substitute another issue for an explicit target. Report cycles or ambiguous labels.

## Definition of Ready

Require one bounded outcome, observable criteria, feasible proof, settled decisions, merged Done prerequisites and one area and autonomy label. Return missing decisions to design. Recheck ownership and status when claiming.

Follow repository policy. Trust boundaries, data integrity, deployment and irreversible effects require reviewed design. Escalate these and other sensitive changes to supervised with a reason. Never downgrade. Check [supervision](references/supervised.md) for plan holds and supervised work.

## Deliver

Use [delivery](references/delivery.md) and resolve sibling skills with the installed prefix. After proof, supervised and `--no-merge` PRs stay open even on resume. Post evidence ending `Ready to merge` and hold for human merge. Only eligible auto issues proceed to [merge](references/merge.md).

Holds set Needs human and `needs-human` with an action comment. Report issue, PR, proof, verdict, CI and next action. End with exactly one line.

- `LOOP_STATUS: DONE` after verified merge
- `LOOP_STATUS: EMPTY` for no matching work
- `LOOP_STATUS: NEEDS_HUMAN` for holds or missing decisions
- `LOOP_STATUS: BLOCKED` for failed checks, dependencies, invalid targets or unavailable proof
