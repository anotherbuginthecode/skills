# Active incident

- Establish affected users, time range in UTC, severity, last known good state, recent changes and incident owner. Follow the service runbook and escalation rules.
- Preserve a short timeline and redacted links to logs, metrics, traces and deployments. Avoid expensive production queries. Never reproduce a damaging failure on live data.
- Prioritize limiting impact. Propose the safest reversible mitigation with owner, prerequisites, risks and the recovery signal. Leave execution and external communication to an authorized operator.
- Distinguish restored service from a proven cause. After recovery, record detection delay, causal chain, contributing conditions and the missing control. Recommend a regression test, monitor or runbook change with an owner and a way to verify it. Deduplicate existing follow-up work.
