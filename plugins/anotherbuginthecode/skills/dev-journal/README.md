# dev-journal

`dev-journal` reads your [Claude Code](https://claude.com/claude-code) sessions for
the day and writes one journal entry: what you were after, what you got, what
you learned, the dead ends, and ideas worth turning into posts or articles.
It saves the entry to Notion, to a local Markdown or text file, or just prints
it in the chat.

It is not a timesheet. The entry is raw material: something you can come back
to when you write a post, prepare a talk, or try to remember why you made a
decision three weeks ago.

## What an entry looks like

[`examples/demo`](examples/demo) has two invented sessions, the digest the
collector keeps from them, and the entry written from it. The entry opens like
this:

```markdown
# 2026-11-30 - A flaky total, a fast cache, and a rate that changes by the hour

**TL;DR:** A test that failed one run in five on CI came from summing floats in a
set's random order; totals are now Decimal and 50 of 50 runs pass. A rates cache
cut the March export from 41 s to 12.4 s but gave every invoice of a day the
same rate, so it was reverted until finance says which timestamp counts.
```

and continues with what you were after, what you got, what you learned, dead
ends, how you worked with AI, content ideas, retro answers, threads to explore,
and the list of sessions. Full text:
[`examples/demo/expected/entry.md`](examples/demo/expected/entry.md).

Every claim in the entry has to come from the sessions. If a result or a
number is not in the transcripts, it does not go in the entry. Content ideas
without facts behind them are marked with what is still missing.

## Install

**As a Claude Code plugin.** dev-journal ships in the
[anotherbuginthecode](https://github.com/anotherbuginthecode/skills) plugin,
which installs all of that marketplace's skills:

```
/plugin marketplace add anotherbuginthecode/skills
/plugin install anotherbuginthecode@anotherbuginthecode
```

The command is then `/anotherbuginthecode:dev-journal`.

**As a plain skill**, to install only this one, for Claude Code or any agent
that reads a skills folder:

```bash
git clone https://github.com/anotherbuginthecode/dev-journal
ln -s "$PWD/dev-journal/dev-journal" ~/.claude/skills/dev-journal
```

The command is then `/dev-journal`, and `git pull` in the clone updates it.
Use `cp -R` instead of `ln -s` if you want a frozen copy. The examples below use
the short form.

Requirements:

- Python 3.10 or later, for the two bundled scripts. No extra packages.
- The Notion connector in Claude Code, only if you want entries in Notion.

## Quick start

```
/dev-journal setup     # once: where to save, language, optional content profile
/dev-journal           # today's sessions in the current folder
```

If you skip `setup`, the first run asks the same questions and saves the
answers.

## Usage

```
/dev-journal [today|session|YYYY-MM-DD|setup|config] [--to notion|file:<path>|chat] [--all-projects] [focus hint]
```

| Argument | What it does |
| --- | --- |
| `today` (default) | Every session with activity today in the current folder |
| `session` | Only the current session |
| `YYYY-MM-DD` | Every session with activity on that local date |
| `--all-projects` | Every project, not just the current folder |
| `--to ...` | Override the destination for this run only |
| `setup` | Create or change the config |
| `config` | Show the active config and any problems with it |

Anything after the arguments is a focus hint, for example
`/dev-journal today focus on the evaluation work`.

Running it twice on the same day merges into the existing entry instead of
creating a duplicate. An entry is unique per date and project.

## Configuration

All your choices live in one JSON file outside the skill, so updating the
skill never touches them:

- `$DEV_JOURNAL_CONFIG`, if set
- otherwise `~/.claude/dev-journal/config.json` (or under `$CLAUDE_CONFIG_DIR`)

```json
{
  "destination": "file",
  "language": "auto",
  "file": { "path": "~/dev-journal/" },
  "content": {
    "profile_files": ["~/.claude/dev-journal/content-profile.md"]
  }
}
```

Every key is optional. The full schema is in
[`references/config.md`](references/config.md) and an annotated example in
[`assets/config.example.json`](assets/config.example.json).

### Destinations

| `destination` | Where the entry goes |
| --- | --- |
| `chat` | Printed in the reply, nothing written to disk (the default) |
| `file` | `file.path` ending in `/`: one `<date>-<project>.md` per day. A `.md` file: entries appended. Any other extension: plain text |
| `notion` | A "Dev Journal" database with Date, Project, Tags, Content status, Ideas, and Sessions properties. The skill finds or creates it and stores its id in the config |

### Content profile

Content ideas are more useful when they fit what you actually publish. A
content profile is one or more Markdown files that say:

- **Audiences:** who you write for. Each idea targets exactly one.
- **Formats:** the shapes your posts take.
- **Themes:** the tags you group posts by.
- **Keep private:** what must never show up in a public idea.

Start from [`assets/content-profile.example.md`](assets/content-profile.example.md),
or point `content.profile_files` at files you already keep, such as an
editorial guide in a content repo. Use `content.instructions` to say where in
those files each piece lives.

Without a profile, ideas are still written, just without the audience, format,
and theme fields. Set `content.enabled` to `false` to drop the section.

### Retro questions

Five default questions close every entry (What broke? What did I decide, and
why? ...). Replace them with your own in `retro_questions`.

## How it works

1. **Load the config.** `scripts/journal_config.py` finds the config, fills in
   defaults, and warns about missing files.
2. **Collect the sessions.** `scripts/collect_sessions.py` reads Claude Code's
   transcripts from `~/.claude/projects/` and keeps only what a journal needs:
   your prompts, Claude's replies, one line per tool call, files changed, and
   commits. Tool output and injected system text are dropped. Long sessions
   keep their beginning and end, where the goal and the outcome are.
3. **Analyze.** Claude reads the digest and pulls out goals, outcomes,
   learnings, dead ends, content ideas, and retro answers.
4. **Write and save** the entry to the configured destination.

You can run the collector on its own to see what Claude reads:

```
python3 scripts/collect_sessions.py --cwd "$PWD" --date 2026-12-02
```

## Privacy

Your transcripts never leave your machine unless you choose Notion as the
destination. Even then:

- Paths are shortened: files inside the project become relative, and your home
  directory becomes `~`.
- The skill is told never to copy secrets, tokens, credentials, customer data,
  or third parties' personal data into an entry.
- Each content idea has a "Can it be public" field, and your profile's "Keep
  private" rules apply to every idea.

Read the entry before you publish anything based on it.

## Limits

- It reads Claude Code transcripts only. Sessions from other coding agents are
  not included.
- Dates are local time. A session that runs past midnight is split across two
  days.
- Commits are detected from `git commit -m` and heredoc commands run through
  Claude. Commits you made yourself in a terminal do not appear.
