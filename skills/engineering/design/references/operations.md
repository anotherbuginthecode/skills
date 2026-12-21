# Operational decisions

Use only the parts that can change the design or its acceptance.

- Define workload, limits and user-visible behavior under saturation. For latency, availability, capacity and cost, record the measurement, window, source and threshold. Separate targets from observations. Ask about material unknowns.
- Trace a normal request and an important failure across trust boundaries. Name the actor, protected data, enforcement point and observable denial. Avoid logging sensitive payloads.
- For persistent changes specify migration ordering, compatibility during mixed versions, safe retries, reconciliation and recovery. Identify the point where rollback stops working and a mitigation before that step.
- Specify the smallest useful production signal, where it is collected and what an operator does when it crosses the limit. Prefer an existing dashboard or alert. Link the runbook.
- For a hard-to-reverse decision follow the repository ADR convention. If none exists, propose a short dated record in docs/adr with context, decision, alternatives, consequences and a link to the design. Keep it proposed until accepted. Supersede older records explicitly.
