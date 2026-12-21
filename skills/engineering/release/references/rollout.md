# Rollout and feedback

Read the service runbook. Provide a plan or assess observed results. Deployment, rollback and data changes require separate authorization.

1. Identify environment, artifact digest and owner. Establish the baseline for errors, latency, throughput and user success. Use thresholds and observation windows agreed in the design or service policy. Surface missing limits.
2. Check configuration, secrets availability without disclosing values, backups and migration ordering. Check old and new clients against transitional schemas. Delay destructive cleanup until rollback is safe.
3. Specify rollout stages, smoke tests, pause criteria and who can stop the rollout. For each failure condition name the recovery action, including data repair or roll-forward if rollback cannot restore state.
4. Compare actual signals to the baseline for the agreed duration. Missing telemetry is a gap. Refer unexpected failures to investigate.
5. Compare the discovery outcome with measured user behavior. Report Released, Deployed and Validated separately with evidence for each. If the result is below target, take the evidence back to discover before proposing more scope.
