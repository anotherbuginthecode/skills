---
name: architecture-review
description: "Review a proposed design, RFC, ADR or technical issue before implementation for material risks and missing decisions."
user-invocable: true
argument-hint: "[proposal, design, RFC, ADR or issue]"
---

# Architecture review

Use one fresh reviewer who did not write the proposal. If that is you, review directly. Stay read-only. If independence is unavailable, return Blocked unless the user explicitly accepts a documented self-review.

Give the reviewer accessible references to the goal, complete proposal, linked material and repository rules. Verify claims about the existing system using relevant code, tests, schemas, configuration or runtime evidence.

## Challenge the design

1. Identify the affected user, expected outcome, success measure, scope, constraints and main tradeoff. Trace one real case from input to observable result.
2. Check ownership, validation, state, side effects, timing, interfaces, compatibility, migration, rollout and rollback. Follow relevant partial failures, retries, cancellation, concurrency, startup, shutdown and recovery.
3. For each changed trust boundary identify the asset, actor, credible misuse, preventive control and proof of safe failure. Check authorization, untrusted inputs, credentials, destructive operations and sensitive data. Test scale, latency, throughput, storage, cost and resource claims only where they change the decision.
4. Require concrete proof for important rules and failure paths. Check how operators detect failure and recover data during mixed-version rollouts. Prefer a simpler choice when it preserves outcome and proof with less state, coupling or operational work.

## Report

Report each material risk once. For a known flaw give the smallest correction. For a missing decision ask a question only when two plausible implementations would produce materially different outcomes. Recommend an answer when evidence supports one.

Include location, trigger or ambiguity, impact and evidence. Mark unsafe or contradictory choices and decisions required before work as Blocker. Mark meaningful remaining risk or a default needing confirmation as Important. Drop style preferences, speculation and local mechanics. Never rewrite, plan or implement the proposal.

State unverified areas and give one verdict.

- Blocked when essential context, evidence, specialist coverage or independent review is missing.
- Request changes for any remaining Blocker or Important item, including unresolved questions.
- Approve when all material items are resolved. An explicitly accepted, recorded default resolves its question.
