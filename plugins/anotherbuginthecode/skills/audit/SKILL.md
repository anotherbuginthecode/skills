---
name: audit
description: "Assess the health of an existing codebase or subsystem. Use for technical debt and maintenance priorities across revisions. Use review for one diff."
user-invocable: true
argument-hint: "[architecture | security | performance | dependencies | maintainability | testing | documentation | reliability] [scope]"
---

# Audit

Work read-only. Identify the revision, requested scope and operational context. For a broad audit, sample representative critical flows and frequently changed code first. Report what the sample excludes. Follow repository policy and use existing local evidence, tests and reports.

## Inspect relevant areas

- Architecture. Compare dependency direction, ownership and invariants with actual call paths and storage boundaries.
- Security. Check defensive policies, permissions, sensitive data handling and existing control reports against documented requirements. Stay within authorized review scope.
- Performance. Use profiles, workload data or reproducible measurements. Separate suspected costs from demonstrated bottlenecks.
- Dependencies. Compare manifests, lockfiles, support windows and maintenance policy. A newer version alone is insufficient reason to upgrade.
- Maintainability. Tie duplication, dead code or coupling to concrete change costs or defects.
- Testing. Identify important outcomes without effective checks. Challenge assertions that mirror implementation.
- Documentation. Trace instructions and contracts against current behavior.
- Reliability. Follow failure, timeout, retry, resource limits, recovery and operational signals.

## Return

Group by cause and order by expected impact, likelihood and cost of delay. For each finding give location, trigger, evidence, observable consequence, smallest correction and validation. Link existing issues where available. Prioritize urgent fixes over optional maintenance.

Keep uncertain leads separate with a decisive next check. State when nothing actionable was found. Avoid scores, quotas and stylistic findings. Return a short list that plan can consume on request. Do not edit code or create tickets.
