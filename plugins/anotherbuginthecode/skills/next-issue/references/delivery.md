# Deliver one issue

1. For auto work honor the flag or recorded `Manual merge requested (--no-merge)` issue comment across resumes. Post once if requested. Block if unverifiable.
2. Require independent `verify` for supervised work, material integration risk or repository policy. Confirm availability first. Otherwise skip it.
3. Resume the existing branch, worktree and PR at the first incomplete step. Otherwise mark In Progress and branch from the updated default branch. Preserve user edits.
4. For unexplained defects require `investigate` CONFIRMED before editing. Otherwise stop with the next diagnostic check. Capture a failing regression test when feasible.
5. Implement only the accepted outcome. Reuse conventions. Update affected docs, architecture, runbooks and signals. Recheck readiness and approvals on scope or risk changes.
6. Test requirements, failures and preserved behavior. Use real commands and a browser for browser behavior. Commit and push passing changes. Create or update one PR with `Closes #N`, outcome and proof. Link it and set In Review.
7. Record required verification matrix and independent code review separately. One qualified fresh reviewer may perform both. Share references. Refresh evidence when base or head SHA changes.
8. Wait for CI and automated reviews. On timeout keep In Review and return BLOCKED. Resolve addressed threads and explain declined findings. Persist fix count on PR. Batch fixes including verify FAIL, two rounds total across checks. Repeat from step 6.

## Definition of Done

Require proven criteria, current docs, independent Approve, required verify PASS, passing checks under policy and no unresolved findings before handoff or merge. Done requires verified merge and issue closure.

For missing decisions or blocked review hold with a recommendation. For failed or missing proof or exhausted fixes hold with evidence and return BLOCKED. End blocker comments with `Human action required`.
