---
name: investigate
description: "Diagnose a bug, regression, failing test or incident with evidence before proposing a fix. Use when the cause is unknown."
user-invocable: true
argument-hint: "<issue, symptom, failing test, trace or incident>"
---

# Investigate

Find the first causal divergence. Work read-only on the repository and services. Use disposable fixtures for experiments. Redact private data. For an active outage first read [incident response](references/incident.md).

1. Establish expected behavior from the contract and observed behavior from a specific example. Record revision, environment, inputs, scope and frequency. Separate impact from symptoms.
2. Reduce to the smallest safe reproduction. Capture the failing observation and a passing control. For intermittent failures record attempts and conditions. When reproduction is unavailable, trace the failing path with logs, code or test evidence.
3. Compare working and failing cases. Check relevant history, configuration, dependency and data changes. Bound the regression window when evidence permits. Timing alone cannot establish cause.
4. Rank plausible explanations. Choose the cheapest check that distinguishes them. Change one variable at a time and test the strongest competing explanation. Stop when evidence discriminates or identify the exact missing observation.
5. Explain the mechanism from trigger to effect. Recommend the smallest correction and a regression check that fails before and passes after. Label any temporary mitigation and its limits.

## Return

Give expected versus actual, reproduction or trace, causal evidence, remaining uncertainty, proposed fix and regression test. End with one verdict.

- `CONFIRMED` when a controlled comparison or direct trace establishes the mechanism.
- `INCONCLUSIVE` when alternatives remain. Name the next discriminating check.
- `BLOCKED` when essential access, evidence or a safe test environment is missing.

Do not edit production code, change live state or claim an untested fix works. The caller owns implementation.
