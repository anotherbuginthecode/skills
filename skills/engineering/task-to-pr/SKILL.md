---
name: task-to-pr
description: "Implement decided work and deliver tested GitHub pull requests. Use when PR delivery is requested, or delegated by next-issue. Skip local-only edits."
user-invocable: true
argument-hint: "<tasks, tickets or milestone>"
---

# Task to PR

One outcome per branch and PR. Read the ticket, repository policy and acceptance criteria. Confirm scope, authority and configured reviewer before writing. Respect supervised holds. For dependent PRs only, read [stacking](references/stacking.md). Independent tasks can proceed separately.

## Deliver

1. Resume the matching branch, worktree and open PR if present. Otherwise branch from the updated default branch. Preserve user edits. Stop for unresolved product or technical decisions.
2. Reuse existing conventions. Avoid speculative abstractions, unrelated cleanup, new dependencies or fallbacks without a demonstrated need. Update docs for changed contracts.
3. Map criteria and invariants to observable checks. Discover real commands from repository instructions, manifests or CI. Test affected failures and unchanged behavior for refactors. Verify browser changes in a browser. Explain any missing automation and supply alternative evidence. Stop if required proof is unavailable.
4. Commit and push passing changes. Create or update one PR with outcome, `Closes #N` for the target issue, and concise proof. Move the ticket to In Review.
5. Invoke the configured independent review once per base/head pair (default `review`). Provide accessible references and proof. Record verdict and reviewed revisions. Block on missing independence or essential evidence.
6. Wait up to ten minutes for CI and automated reviews. If pending at timeout, leave the PR open for a later run. Missing CI is never green. Require explicit repo policy permitting local proof instead for merge. Reply to findings, resolve addressed threads and explain declined findings.
7. Batch valid corrections. Read and persist the fix count on the PR across runs. Allow two fix rounds total for review and CI. Repeat from step 3 after changes. On exhaustion report the blocker. Update proof on the PR and link it from the ticket. Report success only with passing checks, independent Approve and no unresolved findings.

## Merge checks

Leave PRs open by default. In board mode only next-issue may merge. Direct merges require an explicit user request and repository permission.

Before each merge verify the target issue and closing link when applicable. Require independent `Approve` on current base and head, passing required checks, required GitHub approvals and zero unresolved threads. Refresh stale proof after any revision change. Never bypass repository rules. Pin the merge to the reviewed head and confirm GitHub reports merged before closing work.

Return PR, proof, verdict, CI and blockers per task. Continue unrelated ready work.
