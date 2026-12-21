# Supervised work

After a human clears a technical hold, post a fresh plan for approval before restarting. Otherwise run `python3 <skill-dir>/scripts/plan_status.py N` from the checkout under the same GitHub account across runs. Use `--approver LOGIN` only from trusted policy (required for organizations).

- PLAN: post one current plan ending `Awaiting plan approval` and hold.
- WAIT: keep the hold without reposting. Require a fresh exact `Approved` from the authorized human after the latest plan and scope edits.
- RESUME: verify scope still matches. Only then clear this plan hold and deliver.
- HOLD or lookup error: stop for human action.

Never clear technical or merge holds. Always leave supervised merges to humans.
