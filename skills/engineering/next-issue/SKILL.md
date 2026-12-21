---
name: next-issue
description: "Deliver or resume one GitHub issue for a board area. Explicit invocation delegates squash merge for that auto issue only."
disable-model-invocation: true
user-invocable: true
argument-hint: "<area>"
---

# Next issue

Only run on explicit request. Resolve board policy, delivery and review roles from AGENTS.md. Check access, installed roles and the requested `area:*` against actual labels. Require a clean worktree and a healthy default branch. Block on missing configuration, failed CI or unknown status. Wait at most ten minutes for pending checks. Report absent CI and block unless policy explicitly permits local proof.

## Select one

1. In the requested area resume In Review or In Progress first, using the existing branch and PR. Also scan supervised plan holds below. Skip other human holds. Break ties by lowest issue number.
2. Otherwise take the lowest ready Todo without `needs-human`. For every candidate require exactly one area and autonomy label and all numbered prerequisites Done and merged. Block on ambiguous labels, unresolved references or cycles. Escalate sensitive work to supervised per policy. Never downgrade.
3. If none qualify, distinguish human holds (NEEDS_HUMAN), waiting dependencies (BLOCKED) and no work (EMPTY).

## Supervision

Before starting supervised work or checking a plan hold, run `python3 <skill-dir>/scripts/plan_status.py N` from the checkout. Use the same GitHub account across runs. Supply `--approver LOGIN` only from trusted repository policy (required for organizations). After a human clears a technical hold on supervised work, post a fresh plan for approval before restarting.

- PLAN on a new or changed scope: post one current plan ending `Awaiting plan approval`, then hold. Never reclassify another kind of hold.
- WAIT: keep the hold until a fresh exact `Approved` from the owner or designated approver. Skip pending holds without reposting.
- RESUME: verify scope still matches the plan. Only then clear this plan hold and resume.
- HOLD or lookup error: require human action. Never clear a technical or merge hold.

## Deliver

Move selected work to In Progress unless already In Review. Run the configured delivery role for this issue only, without merge authority or stacking. Resume existing proof and retry count. Keep open PRs In Review. For missing decisions or blocked review, comment the question and recommendation. For failed proof or exhausted fixes, report evidence and BLOCKED. End these blocker comments with `Human action required`. All holds set Needs human and `needs-human` and return NEEDS_HUMAN unless blocked.

On pending CI after timeout leave the PR In Review and return BLOCKED. For supervised success, post proof ending `Ready to merge`, then hold for human merge. For auto only, apply the task-to-pr merge checks to the current PR, squash merge and verify merged, issue closed and board Done. Never mark incomplete work Done.

Report issue, PR, proof, review, CI and next action. End with exactly one line `LOOP_STATUS: DONE`, `LOOP_STATUS: EMPTY`, `LOOP_STATUS: NEEDS_HUMAN` or `LOOP_STATUS: BLOCKED`.
