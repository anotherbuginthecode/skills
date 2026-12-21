---
name: prioritize
description: "Rank an existing backlog by user impact, urgency and dependencies. Recommend the next ready issue. Use plan to create tasks."
user-invocable: true
argument-hint: "[goal, area or milestone] [--apply]"
---

# Prioritize

Default to a read-only recommendation. Establish the goal, constraints and scope from the request and repository. Read the relevant board, open issues, linked PRs and decided requirements. Fetch summaries first, then inspect contenders, blockers and disputed priorities. Disclose incomplete coverage.

## Decide the order

1. Preserve commitments and active work. Separate ready Todo items from missing decisions, unmet dependencies, duplicates, cycles and human holds. Apply the same readiness and autonomy rules as next-issue. Include important blockers outside scope as context only.
2. Compare the user impact of delay, deadline evidence, reliability risk and work unlocked. Consider effort and reversibility when impact is comparable. Use evidence from incidents, feedback and commitments. Never invent estimates or assign points for missing data.
3. Recommend P0 for immediate material harm or a verified hard deadline, P1 for the next valuable outcome or enabling prerequisite, P2 for deferrable work. A ready prerequisite may inherit urgency when it directly unblocks a higher priority. Explain why. An urgent blocked issue remains blocked.
4. Among ready tasks sort P0, P1, P2, then unranked, breaking ties by lowest issue number. Explain the tradeoff that could reverse the leading choice. Ask for a decision only if it changes the recommendation.

## Return

Lead with the next ready issue or the reason none qualifies. Give a compact ordered list with issue, proposed priority, supporting evidence and dependencies. Explain changes from existing priorities and any difference between this recommendation and the current board.

Only an explicit user `--apply` request authorizes [saving priorities](references/apply.md). Preserve human overrides. Never change status, labels, autonomy or dependencies, start implementation or publish tickets.
