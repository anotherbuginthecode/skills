# Auto merge

Recheck `autonomy:auto`, issue, `Closes #N`, default base and absence of human holds or `--no-merge`. Require independent Approve and any required verify PASS on current base and head, passing required checks, GitHub approvals and zero unresolved threads. Refresh stale proof first. Never bypass repository rules.

Squash merge pinned to the reviewed head. From the checkout run `python3 <skill-dir>/scripts/check_done.py ISSUE PR REVIEWED_BASE_SHA REVIEWED_HEAD_SHA` with numbers and full SHAs from review. Retry pending evidence reads only. On any failure report BLOCKED and reconcile the existing PR. Never repeat the merge. After confirmation set and verify board Done. Merge grants no publication or deployment authority.
