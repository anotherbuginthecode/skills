---
name: estimate
description: "Build a business case from a use case, current drivers and savings target. Quantify coverage, time and cash savings, break-even, ROI, PERT effort and a quote."
user-invocable: true
argument-hint: "<use case, current drivers and savings target>"
---

# Estimate

Accept a description, notes or a table. Answer in the user's language in chat. Keep business data local. Ask up to five missing questions at a time, ranked by decision impact. Reuse answers and show what can already be calculated.

Tag material inputs **Measured**, **Reported**, **Derived**, **Assumed** or **Target** with source and qualitative confidence. Label unknowns. Never turn targets into forecasts or invent benchmarks. Use the [calculator](references/model.md) for supported arithmetic. Show units and one worked example.

## Five questions

1. **Baseline.** What does today's process cost? Trace one case. Normalize volume, working days, active minutes by step, loaded hourly rate, quality and correction costs. Separate elapsed lead time, active handling time and peak throughput. Reconcile against staffed hours. Count rework once. Pin down the target's unit, denominator and deadline. With current data alone use `--baseline` to show the required reduction and remaining budget per case.
2. **Coverage.** Which segments qualify? Show total → eligible → attempted → successful cases. Divide successes by total for effective automation. Preserve excluded work and avoid counting the same case across steps.
3. **Performance.** Compare current and residual minutes by activity including checks, failure handling and retries. Project hours saved and remaining, workload reduction, FTE capacity and time value by day, month and year where supported. Identify how capacity will actually be used.
4. **Economics.** Estimate [effort and price](references/effort.md) separately from benefits. Compare conservative, expected and optimistic scenarios with explicit drivers. Show one-off and recurring costs, net benefits, payback, first-year ROI, ramp and gap to target. Separate theoretical capacity value from realizable cash. Solve for minimum adoption and successful cases to recover costs in 12 months or the requested window. Where data is missing, show conditional bounds and the missing measurements.
5. **Validation.** Stress one assumption at a time. Rank up to three by their effect on the decision. Define an [offline, shadow and assisted pilot](references/validation.md) with a KPI scorecard. Quality and safety can veto a positive return.

Lead with the recommendation, forecast versus goal, limiting assumption and next decision. Follow with compact tables for the five questions. Give a range for pilot and rollout effort, dependencies and unresolved scope. Skip redundant narrative. No tickets, implementation or board changes.
