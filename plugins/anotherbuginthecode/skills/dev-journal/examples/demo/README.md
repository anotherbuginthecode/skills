# Demo

Two invented Claude Code sessions from one day of work on a fictional
`invoice-api` project, so you can see what dev-journal reads and writes
without using your own transcripts.

| Path | What it is |
| --- | --- |
| `claude-config/projects/-Users-demo-code-invoice-api/*.jsonl` | The raw transcripts, in the same format Claude Code writes |
| `expected/digest.md` | What `scripts/collect_sessions.py` keeps from them |
| `expected/entry.md` | An entry written from that digest, with no content profile |

The transcripts include things the collector must drop: a system reminder,
raw tool output, a subagent's notes, and a message from the day before.

## Run the collector on the demo

From the skill folder:

```bash
TZ=UTC HOME=/Users/demo CLAUDE_CONFIG_DIR=examples/demo/claude-config \
  python3 scripts/collect_sessions.py --cwd /Users/demo/code/invoice-api --date 2026-11-30
```

`TZ` and `HOME` pin the times and the `~` shortening so the output matches
`expected/digest.md` on any machine.

`expected/entry.md` is a reference, not a fixed output: Claude's wording
changes from run to run. What should not change is that every fact in it can be
traced back to the digest.
