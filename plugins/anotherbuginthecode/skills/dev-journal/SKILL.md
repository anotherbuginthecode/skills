---
name: dev-journal
description: Turns today's Claude Code sessions in the current folder (or one session, a past day, or every project) into a dev-journal entry - what was sought, what was achieved, what was learned, dead ends, and ideas for posts, blogs, and further exploration - and saves it to Notion, a local .md/.txt file, or the chat. Reads Claude Code transcripts only. Invoked explicitly via /dev-journal, not triggered automatically.
disable-model-invocation: true
user-invocable: true
argument-hint: "[today|session|YYYY-MM-DD|setup|config] [--to notion|file:<path>|chat] [--all-projects]"
---

# Dev journal

Read the user's Claude Code sessions and write one journal entry for the day. The entry is raw material for later: posts, blog articles, talks, and ideas to explore. It is not a timesheet.

All user-specific choices (where to save, language, audiences, formats, themes, retro questions) live in a config file outside this skill. Never assume a path, an audience, or a content strategy that the config does not state.

## 1. Parse arguments

| Argument | Meaning | Default |
| --- | --- | --- |
| `today` | Every session with activity today in the current folder | yes |
| `session` | Only the current session. Its id is the newest `.jsonl` in the project folder, or the one the user names | |
| `YYYY-MM-DD` | Every session with activity on that local date | |
| `setup` | Create or change the config, then stop. See step 2 | |
| `config` | Show the active config and any problems with it, then stop | |
| `--all-projects` | Every project folder, not just the current one | off |
| `--to notion` / `--to file:<path>` / `--to chat` | Destination for this run only | from config |

Free text after the arguments is a focus hint, for example "focus on the evaluation work". Use it to weigh what goes in the entry.

## 2. Load the config

Run the bundled loader. It finds the config file, fills in defaults, expands `~`, and checks that the files it names exist.

```bash
python3 "<this skill's directory>/scripts/journal_config.py"
```

It prints the resolved config as JSON, with three extra keys: `_path` (the config file), `_exists` (whether it was found), and `_warnings` (problems to tell the user about). The config file is `$DEV_JOURNAL_CONFIG` if set, otherwise `dev-journal/config.json` inside the Claude config folder (`$CLAUDE_CONFIG_DIR`, or `~/.claude`). The full schema is in `references/config.md`. An annotated example is in `assets/config.example.json`.

- **`config` argument:** show `_path`, the destination, the language, the content profile files, and every warning. Stop.
- **`setup` argument, or `_exists` is false:** run the setup below, then continue with the run (or stop, if the argument was `setup`).
- **Warnings:** mention each one in a single line, then continue with what works.

### Setup

Ask these questions in one message. Offer the default for each one.

1. **Destination:** `notion`, `file` (with a path: a `.md` or `.txt` file to append to, or a folder for one file per day; default `~/dev-journal/`), or `chat`.
2. **Language:** default `auto` (the language the user writes their prompts in).
3. **Content profile (optional):** files that describe who the user writes for. They can point to existing files, have this skill create a profile from `assets/content-profile.example.md`, or skip. Without a profile, content ideas are still written, just without audience, format, and theme fields.
4. **Retro questions:** keep the five defaults, or give their own.

Write the answers to the config path from the loader, creating the folder if needed. If the user asked for a profile template, copy `assets/content-profile.example.md` to `content-profile.md` in the same folder as `_path`, add that path to `content.profile_files`, and tell the user to fill it in. Do not ask the setup questions again on later runs.

## 3. Collect the sessions

Run the bundled script. It strips injected system text and tool output and keeps prompts, replies, tool-call summaries, changed files, and commits. It shortens paths: files inside the session's folder become relative, and the home directory becomes `~`.

```bash
python3 "<this skill's directory>/scripts/collect_sessions.py" --cwd "$PWD" [--date YYYY-MM-DD] [--session ID] [--all-projects]
```

- Exit code 3 means no activity in that scope. Say so and stop. Suggest `--all-projects` or another date if that would help.
- Exit code 2 means no sessions folder exists for this directory. Suggest `--all-projects`.
- The output is capped near 120k characters. Long sessions keep their opening and their end, where the goal and the outcome live. If a trimmed session looks central to the day, re-run with `--session <id> --max-chars 60000` to read it in full.
- Sessions are read from `$CLAUDE_CONFIG_DIR/projects` if that variable is set, otherwise `~/.claude/projects`.

The current session is included. Ignore the turn that invoked this skill and everything after it.

## 4. Analyze

Read the digest as a senior engineer and writer would read a colleague's lab notebook. Separate what happened from what is worth telling.

Extract:

- **Goals.** What the user was trying to find out or build, in their own terms. Merge goals that recur across sessions.
- **Outcomes.** What exists now that did not exist this morning: code, decisions, documents, commits, answers. Be concrete and name files, tools, and numbers.
- **Learnings.** Things that were non-obvious: a surprising tool behavior, a wrong assumption corrected, a technique that worked, a trade-off settled. Learnings are the most valuable part. Prefer a sharp specific fact to a general lesson.
- **Dead ends and friction.** Approaches that failed and why, places where the AI misunderstood, time sinks. These often make the best post material.
- **How the AI was used.** Delegation patterns, prompts or skills that worked, places where the human had to steer.
- **Content ideas.** Post or blog seeds, written to the rules in "Content ideas" below. Skip them if `content.enabled` is false.
- **Threads to explore.** Open questions and ideas that came up and were not pursued.
- **Retro answers.** One line for each question in `retro_questions`.

### Content ideas

If `content.profile_files` is not empty, read every file in it before writing ideas, then apply `content.instructions` if set. From the profile, take:

- **Audiences:** who the user writes for. Keep only ideas that fit one of them. List an idea that fits only some other audience in one line under "Other ideas".
- **Formats:** the post or article formats the user uses.
- **Themes:** the allowed tags.
- **Privacy rules:** what must never be public.

If the profile does not define one of these, leave that field out of every idea. Do not make up audiences, formats, or themes.

Fill in these fields for each idea:

- **Title:** a possible first line of 10 to 12 words. Include a number or a named thing if there is a real one.
- **What I want to say:** one or two sentences.
- **Why it matters to the reader:** what the reader does differently after reading it. With a profile, name the audience's actual job.
- **Facts and data from today:** only things that were measured or observed: numbers, episodes, decisions. Give the source of each one (a file, test case, commit, or session id).
- **Material:** screenshots, tables, outputs, or diagrams that could become the post's image, with their path or link.
- **What's missing:** what still has to be found out, decided, or measured before the post can be written. Write "Nothing" if the idea is ready.
- **Can it be public:** what can be shown and what must stay private, such as private repos, client names, internal systems, or terms of service.
- **Audience** (profile only): exactly one audience from the profile.
- **Format** (profile only): one format from the profile. Add `blog` if the idea needs more room than a post.
- **Themes** (profile only): two to four tags from the profile.

Do not invent facts to make an idea look ready. If there are no facts, the idea goes in with "What's missing" filled in, or it is dropped.

### Retro questions

Answer each question in `retro_questions` in one line, from today's sessions. If the sessions do not answer a question, write "-".

### Rules

- Write only what the digest supports. Do not invent results, numbers, or motivations. If an outcome is unclear, say it is unclear.
- Skip mechanical work such as listing files or installing dependencies unless it taught something.
- Never copy secrets, tokens, credentials, customer data, or personal data of third parties into the entry. Describe them generically.
- Do not write absolute paths that reveal a username or a machine layout. Use paths relative to the project, or `~`.
- Write in the configured language. With `auto`, use the language of the user's prompts. Keep code identifiers and commands as they are.

## 5. Write the entry

Use this structure. Omit a section only when it would be empty. Omit the profile-only fields when there is no profile.

```markdown
# <YYYY-MM-DD> - <short headline for the day>

**TL;DR:** <two or three sentences>

## What I was after
## What I got
## What I learned
## Dead ends and friction
## How I worked with AI
## Content ideas
### <Title>
- What I want to say:
- Why it matters to the reader:
- Facts and data from today:
- Material:
- What's missing:
- Can it be public:
- Audience:
- Format:
- Themes:
### Other ideas
- <one line each>
## Retro questions
1. <question>
## Threads to explore
## Sessions
- <HH:MM-HH:MM> <title> - <project folder name> - `<session id>`
```

Translate the headings into the configured language.

## 6. Save

An entry is unique per date and project. The project is the basename of the project folder. With `--all-projects`, the project is `all`. Before writing, look for an existing entry with the same key. If one exists, merge into it: keep what is there, add what is new, and update the TL;DR and session list. Do not create a duplicate.

### Notion

Use the Notion MCP tools. If they are not connected, tell the user to connect the Notion connector, then fall back to `chat` for this run.

1. If the config has no `notion.database_id`, open `notion.url` if it is set. Otherwise search Notion for a database named "Dev Journal". If none exists, create it under `notion.parent_page` if set, or as a private page, with these properties:
   - `Name` (title)
   - `Date` (date)
   - `Project` (select)
   - `Tags` (multi-select) - only when the profile defines themes. Holds the themes of the entry's content ideas
   - `Content status` (select: `Raw`, `Drafting`, `Published`) - new entries are `Raw`
   - `Ideas` (number) - how many content ideas the entry has, not counting "Other ideas"
   - `Sessions` (number)

   Save the database id, data source id, and URL to the config file.
2. Query the database for a row with the same `Date` and `Project`. Update it if one exists. Otherwise create a page with the properties above and the entry body as content.
3. Reply with the page link.

### File

Use `file.path` (the loader has already expanded `~`). Create parent folders if needed.

- A path ending in `/`, or an existing folder: write one file per day, `<folder>/<YYYY-MM-DD>-<project>.md`.
- `.md`: append the entry as Markdown. If a heading for the same date and project already exists, replace that section with the merged entry.
- `.txt` or any other extension: write the same content as plain text. Use underlined headings (`====` and `----`) and `-` bullets, with no Markdown syntax.

Reply with the file path.

### Chat

Print the entry in the reply. Do not write anything to disk.

## 7. Report

End with three lines at most: where the entry went, how many sessions it covers, and the strongest content idea. Do not repeat the whole entry unless the destination is `chat`.
