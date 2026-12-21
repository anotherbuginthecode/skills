---
name: design
description: "Propose a feature or system change when consequential product or technical decisions remain. Use architecture for implemented systems."
user-invocable: true
argument-hint: "<feature, problem or brief>"
---

# Design

Read the request, repository instructions, linked material and relevant implementation. Reuse settled choices and any confirmed discovery brief. If the underlying need is unresolved, recommend discover before designing. Ask only questions that block a consequential decision, with a recommended answer. Leave reversible local mechanics to implementation.

Write `docs/<feature-slug>/design.md`. Mark it Proposed for review. Keep existing anchors on updates. Give each fact one home and refer back to it. Include only sections that inform a decision, handoff or check.

## Content

1. **Requirements.** Who needs what outcome, why, constraints and exclusions.
2. **User experience.** Follow a real user, operator or caller from input to visible outcome. Include relevant empty, denied, invalid and failed cases with recovery.
3. **Technical decisions.** Explain changed responsibilities, interfaces and data. For each consequential choice give the reason and main tradeoff. Link current architecture. Discuss alternatives only when they explain a choice.
4. **Acceptance and proof.** Pair each observable condition and invariant with a command, automated scenario or manual check and expected result. Choose unit checks for local rules, integration checks for boundaries and end-to-end checks for critical user journeys. Include affected failures. Preserve existing `AC-n` and `INV-n` meanings. Assign new IDs in sequence without reuse.
5. **Open questions.** Give a recommended default and identify any blocker to planning or implementation.

## Check applicable risks

For operational limits, migrations or difficult-to-reverse choices read [operational decisions](references/operations.md).

- Choose a core stack for new systems. Justify new dependencies or version constraints elsewhere.
- Specify compatibility, identifiers, migrations, rollout and rollback where contracts change.
- Explain partial failures, retries and limits, cancellation, concurrent changes, startup and shutdown when relevant.
- Identify trust boundaries, authorization, sensitive data and operational limits. Say what happens at the limit.

Read once for missing decisions, ambiguous outcomes and unsupported assumptions. Check whether a new teammate could explain the change and verify each rule. Remove repetition and filler. Record unresolved gaps. On approval, preserve the decided version for planning. Record consequential decisions once in an ADR and link it.

Return the path, main choice and tradeoff, blockers and review result. Stop before planning or implementation.
