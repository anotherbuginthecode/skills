---
name: verify
description: "Independently check observable behavior against acceptance criteria on a specific revision. Use for acceptance testing, critical changes and integration proof."
user-invocable: true
argument-hint: "<issue, PR, design, feature or revision>"
---

# Verify

Use one fresh verifier who did not implement the change. If that is you, work directly. A qualified independent reviewer may also perform this check. Return BLOCKED if independence is unavailable. Leave tracked files, external systems and PRs unchanged.

## Establish the contract

Resolve the decided source, exact candidate and base revisions, environment and affected users. Derive expected results from the requirements before inspecting implementation or test assertions. Preserve AC and INV identifiers. Flag ambiguous requirements and missing evidence instead of guessing.

## Exercise it

1. Choose the smallest checks that distinguish correct from broken behavior. Include affected negative cases, boundaries and regressions. Use real integration boundaries where they matter and a browser for browser behavior.
2. Run focused commands in isolation with disposable data. Exercise a failing control or previous revision where safe. Check that assertions would detect the defect. Flag mocks that bypass the behavior under test.
3. Reuse trusted evidence only for matching revisions, environments and scenarios. Independently exercise the highest-risk path. Report untested behavior even when CI is green. Never equate a skipped or unavailable test with success.

## Return

Identify revisions and environment. Give one compact row per requirement with expected result, observed result, command or evidence link, and `PASS`, `FAIL` or `UNVERIFIED`. Include reproduction details for failures. Name the smallest missing check for each gap.

End with one verdict in priority order.

- `FAIL` for any observed contract violation.
- `BLOCKED` for missing independence, an empty or ambiguous contract, stale evidence or any required UNVERIFIED row.
- `PASS` only when all required behavior is demonstrated on the candidate.

Code review remains a separate verdict. Never approve a PR or authorize merge here.
