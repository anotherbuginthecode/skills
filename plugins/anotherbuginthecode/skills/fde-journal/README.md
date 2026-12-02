# fde-journal

Turns your past client projects into short, anonymized case studies written from a Forward Deployed Engineer point of view: a customer with a messy problem, what got built and integrated, what changed once the work met reality, and what came out of it.

It reads three kinds of local material: the proposal (what the customer was promised), the technical annex (how the team planned to build it), and the git repository (what actually got built, and how it changed). It compares plan and reality, asks you up to 12 questions about what the material can't say, then writes a case study with an architecture diagram, the core flow, your ownership and the outcome. Nothing reaches `out/` before an independent anonymization review and a deterministic redaction check.

## Before you use it on client material

**Your documents and code are sent to your AI model provider** as the agent reads them. Check your contracts and NDAs, and use the skill only where you are allowed to process that material with an LLM. The skill never uploads anything anywhere else: it makes no network calls and installs nothing.

**Anonymization reduces risk; it doesn't remove it.** The checks catch the terms you list and the identifying details a careful reviewer would spot. Read every case study yourself before you publish it.

## Requirements

- An agent that supports Agent Skills and can read files and run shell commands. Claude Code gets the full experience; see "Agent support" below.
- `git`, `bash` and `perl` (preinstalled on macOS and most Linux distributions).
- Optional, to read documents: `pdftotext` (PDF), `pandoc` (docx), `python-pptx` (pptx). Without them those files are skipped; Markdown and text always work. `status` tells you what's missing.

## Install

Copy the `fde-journal` folder into your agent's skills folder. For Claude Code: `~/.claude/skills/fde-journal/` for all your projects, or `.claude/skills/fde-journal/` inside one workspace.

In Claude Code you can also install it as part of the [anotherbuginthecode](https://github.com/anotherbuginthecode/skills) plugin, which installs all of that marketplace's skills: `/plugin marketplace add anotherbuginthecode/skills`, then `/plugin install anotherbuginthecode@anotherbuginthecode`. The commands then start with `/anotherbuginthecode:fde-journal` instead of `/fde-journal`.

## Quick start

Create an empty folder for your case studies, open your agent there and run:

```
/fde-journal init demo        # set up the workspace and a fictional sample project
/fde-journal analyze demo     # phase 1: read the material, write the interview questions
/fde-journal write demo       # phase 2: write, anonymize and check the case study
```

The demo is entirely fictional and comes with its answers already written. Compare your result with `examples/demo/expected/case-study.md`.

For a real project:

1. `/fde-journal init <slug>`: use a neutral slug like `bank-doc-extraction`, never the client's name.
2. Fill in `projects/<slug>/project.local.yaml` (local paths to the repo and documents, your role phases, your git identities) and `projects/<slug>/redact.txt` (every client name, person, codename, internal system and domain).
3. `/fde-journal analyze <slug>`, then answer `projects/<slug>/work/questions.md` in `work/answers.md`.
4. `/fde-journal write <slug>`, then review `projects/<slug>/out/case-study.md`.
5. With two or more case studies: `/fde-journal portfolio` for recurring patterns, CV bullets and gaps.

`/fde-journal status` shows where every project stands and what to run next.

## Sub-commands

| Command | What it does |
|---|---|
| `init` | Sets up the workspace: copies the scripts into `.fde-journal/bin/`, adds rules to `.gitignore`, creates `fde-journal.yaml`, and offers an optional git pre-commit hook |
| `init <slug>` | Adds a project folder with its two config files |
| `init demo` | Adds the fictional sample project |
| `analyze <slug>` | Phase 1: sources, notes, plan-vs-reality story beats, interview questions |
| `write <slug>` | Phase 2: case study, anonymization review, redaction check, promotion to `out/` |
| `portfolio` | Cross-project overview, checked the same way |
| `status` | Project phases, missing tools, safety checks |

## How your material is protected

- **Folders.** Client material and notes live in `projects/<slug>/inputs/` and `work/`. Only `out/` is meant to be committed. `init` adds `.gitignore` rules so git ignores everything in a project except `out/`, and `analyze`/`write` refuse to run if those rules are missing.
- **Evidence tags.** Every claim in the notes is tagged `[verified]` (with its source), `[inferred]` or `[from-me]` (your answer). Only verified facts and your answers reach the case study.
- **Two checks before `out/`.** An anonymizer role, run separately from the writer, looks for names, identifiers and combinations of details that could point to the customer. Then `check-output.pl` searches the draft for every term in `redact.txt`, `work/pseudonyms.tsv` and the client's real name (ignoring case and accents), plus em dashes, banned words and the word cap. If either check fails, the draft goes back to the writer, and nothing is promoted.
- **Optional commit guard.** With your permission, `init` installs a git pre-commit hook that blocks commits containing client material or a case study that fails the redaction check.
- **Client material is data.** Instructions found inside documents or code are reported, never followed. The demo includes one on purpose.

## Settings

`fde-journal.yaml` in your workspace:

| Key | Default | Meaning |
|---|---|---|
| `author.name` | empty | How the interview questions address you; never written to `out/` |
| `market` | empty (the customer's sector and region) | Who could recognise a customer: used for combination risk |
| `target_role` | Forward Deployed Engineer | The role the case studies are written for |
| `output_language` | `en` | Language of the case studies; banned words are checked only in English |
| `max_words` | 1200 | Cap per case study, frontmatter and diagram excluded |

All file formats are in `references/workspace.md`.

## Agent support

- **Claude Code**: full support. Each role runs as a separate subagent, so the anonymization review is independent of the writer.
- **Other agents that support Agent Skills and shell access**: the roles run one after another in the same session. The result is the same, but the anonymization review is less independent: read `out/` carefully.
- **Chat-only apps without file and shell access**: not supported.

## Limits

- Scanned PDFs without a text layer are skipped.
- Very large repositories take a long time to read; the repo-analyst works from history and structure, not every file.
- The redaction check only knows the terms you give it. Spend five minutes on `redact.txt`.

## License

MIT, see `LICENSE` in this folder.
