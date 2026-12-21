---
name: plan
description: "Split an approved design or decided brief into ordered, independently verifiable tasks. Publish tickets only on explicit request. Skip for a single coding task."
user-invocable: true
argument-hint: "<design, brief, issue, or request>"
---

# Plan

Read the request, decided source, repository instructions and relevant code. If a missing decision affects behavior, contracts, security, operations, cost or proof, return the blocking question and recommendation to design. Leave reversible local choices to the implementer.

Split by working outcomes, each small enough for one agent run and PR. Assign shared contracts once. Separate refactoring if it hides a behavior change. Order dependencies, reject cycles and add milestones only for meaningful delivery boundaries. No standalone scaffolding without a verifiable result.

## Each task

- Title and purpose. Say what changes, for whom and why in plain words. Keep IDs and mechanics below.
- Done when. Give only distinct observable outcomes, applicable failure cases and invariants. Preserve existing PRD, AC and INV identifiers and meanings.
- Proof. Pair each outcome with a verified command or a specific scenario and expected result. If no runnable check exists, describe the check to add. Never invent commands.
- Agent notes. Link the decided source, pinned when needed. Record task-specific constraints and likely scope mistakes. If the source is inaccessible, include the required decisions.
- Depends on. Use task names in chat, issue numbers when published, or None.

Remove repeated background. Can a reader explain the result and can a new agent deliver and verify it without a consequential decision?

## Delivery

Default to chat. Never implement or create a plan file. Publish only if requested. Use the repository issue template, mapping the fields above once. For repositories using the autonomy board, confirm the target board, allowed labels and policy before writing. Apply exactly one area and one autonomy label per issue. Resolve prerequisites first, reuse matching tickets from the same plan, then verify issue links and Todo placement for new tickets. If any step fails, report existing links and pending work. Never duplicate a ticket on retry.

Return ordered tasks or published links with dependencies and blockers. Omit a second summary.
