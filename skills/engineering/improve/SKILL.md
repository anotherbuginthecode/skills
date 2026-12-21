---
name: improve
description: "Simplify existing code while preserving behavior. Use for focused refactoring, duplication, naming or dead code."
user-invocable: true
argument-hint: "[files, diff or focus]"
---

# Improve

1. Identify the target from the request or current diff. Read the surrounding code and tests. State the observable behavior, interfaces, data and errors to preserve.
2. Identify a concrete cost such as duplicated logic, hidden state, unnecessary indirection or an unclear name. If no demonstrable improvement exists, leave the code unchanged and say why.
3. For uncovered behavior, add focused tests and run them on the original code first. Commit tests separately only when the workflow authorizes commits. If automation is impractical, explain why and provide other evidence.
4. Make the smallest edits that remove the cost. Respect existing conventions and exclude unrelated cleanup or behavior changes.
5. Rerun affected checks. Report the simplification, preserved behavior, evidence and any remaining gap.
