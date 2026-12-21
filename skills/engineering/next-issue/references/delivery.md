# Deliver one issue

1. On auto issues check for the issue comment `Manual merge requested (--no-merge)`. Post it once if the flag is supplied. Honor either signal across resumes. Block if unverifiable.
2. Reuse branch, worktree, PR and current proof. Resume at the first incomplete step. For new work mark In Progress and branch from the updated default branch. Preserve user edits.
3. Implement only the accepted outcome. Reuse conventions. Avoid speculative abstractions and unrelated changes. Update docs for changed contracts.
4. Map criteria and invariants to real checks from manifests, CI or repository instructions. Test affected failures and preserved behavior. Verify browser changes in a browser. Explain gaps and alternative evidence.
5. Commit and push verified changes. Create or update one PR with `Closes #N`, outcome and proof. Link it from the issue and mark In Review.
6. Obtain independent review from the configured reviewer once per base/head SHA pair. Provide task and proof by reference. Record revisions and verdict. Refresh stale proof. Self-review cannot authorize merge.
7. Wait up to ten minutes for CI and automated reviews. On timeout keep In Review and return BLOCKED. Missing CI requires explicit permission for local proof. Address findings, explain declined ones and resolve handled threads.
8. Batch corrections. Persist and check the PR’s fix count across runs. Allow two rounds total for review and CI. Repeat from step 4 after fixes. Require passing checks, independent Approve and no unresolved findings.

For missing decisions or blocked review, hold with a recommendation. For failed proof or exhausted fixes, hold with evidence and return BLOCKED. End blocker comments with `Human action required`.
