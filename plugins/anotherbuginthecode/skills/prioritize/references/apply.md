# Save priorities

Resolve one linked, open project in the current repository. Confirm the scope from the request. Stop on ambiguous targets. Use only in-scope ready Todo issues with sufficient evidence. Exclude holds and manual overrides.

Use the canonical project URL without a view suffix. Pass issue numbers without #. Preview the changes first.

```sh
python3 <skill-dir>/scripts/set_priority.py <project-url> 42:P0 57:P1
```

Check the preview against the decision. Only for explicit `--apply` repeat with `--apply`. This can create the single-select Priority field with P0, P1 and P2 if absent. Leave incompatible fields untouched. No other board fields are changed.

Report saved and unchanged values. On any failure, report partial progress, re-read state and reconcile before retrying. Never assume a batch was atomic.
