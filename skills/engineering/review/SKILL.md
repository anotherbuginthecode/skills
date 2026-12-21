---
name: review
description: "Read-only, independent review of code, diffs, commits or PRs for defects and missing proof. For proposals use architecture-review."
user-invocable: true
argument-hint: "[diff, branch, commit, PR, or file path]"
---

# Review

Use one fresh reviewer who did not implement the change. If you are that reviewer, work directly. Never edit files or post comments. If independence is unavailable, return Blocked unless the user explicitly accepts self-review. Label self-review and never represent it as independent or as GitHub approval.

## Scope

Use the named target. Otherwise compare the current branch with the default branch and include staged, unstaged and untracked changes. Stop if empty. For a stacked PR use its actual base. Give the reviewer the task, acceptance criteria, repository rules, base and head, and test evidence by reference where accessible. Include local changes explicitly when the reviewer cannot see them.

## Checks

1. Trace the required outcome for the affected user or caller. Check every human-written changed line in context. For generated content check the source and sample the result.
2. Follow relevant failures, trust boundaries, data integrity, compatibility, migrations, concurrency and operations. Check docs and operational signals for changed contracts. For migrations check mixed versions, data preservation and rollback or recovery evidence. Flag missing specialist evidence if material.
3. Match each criterion and cited AC/INV to proof. Reuse a verify matrix after checking its coverage and revision. A required FAIL needs changes. Check whether tests detect broken behavior and cover affected failures. Flag tests that copy implementation logic. Run focused, read-only checks when they could change the verdict. Passing CI alone proves little.
4. Report only problems introduced or exposed by the change. Require a concrete trigger and impact supported by code, a test or a reproduction. Drop style preferences and speculation. List unresolved evidence gaps separately.

## Return

Identify the revision reviewed and review type. Order findings by impact, one per cause.

- [Priority] file:line | trigger → observable impact | evidence | smallest fix

Must fix means unsafe to merge or broken required behavior. Should fix means a real defect or reliability risk to correct before merge. Could fix is optional, including a demonstrably simpler solution preserving behavior and proof.

Say when there are no findings. Name unverified areas and the missing check. End with exactly one verdict, applying the first matching rule.

- Blocked if missing context, independence or evidence prevents judging a material risk, including required verification that is absent or BLOCKED.
- Request changes for any Must fix or Should fix, including demonstrated gaps in required tests.
- Approve only when requirements and applicable rules are satisfied and any remaining findings are optional.
