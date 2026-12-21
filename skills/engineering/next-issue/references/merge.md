# Auto merge

Recheck `autonomy:auto`, the target issue, `Closes #N`, default base and absence of human holds or `--no-merge`. Require independent Approve on current base and head SHAs, passing required checks, GitHub approvals and zero unresolved threads. Refresh stale proof before proceeding.

Stop if any condition fails. Never bypass repository rules. Squash merge pinned to the reviewed head. Confirm GitHub reports merged, the issue closed and board Done before returning DONE.
