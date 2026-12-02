# Workspace and file formats

This file is the single definition of every file the skill reads or writes in the user's workspace. Other files refer to it instead of redefining these formats.

## Workspace layout

The workspace is the folder where the user runs the skill. `init` creates it.

```
<workspace>/
  fde-journal.yaml           # workspace config (see below)
  .gitignore                 # contains the managed fde-journal block
  .fde-journal/bin/          # copies of the skill's scripts, made by init (ignored by git)
  portfolio/overview.md      # written by `portfolio`
  projects/<slug>/
    project.local.yaml       # real names, dates, sources (never committed)
    redact.txt               # sensitive terms (never committed)
    inputs/                  # optional local copies of the material (never committed)
      repo/<name>/           # local git repositories
      proposal/  annex/  extras/
    work/                    # intermediate notes, real names allowed (never committed)
      sources.md  docs-notes.md  repo-notes.md  delta.md
      questions.md  answers.md  draft.md  pseudonyms.tsv  tmp/
    out/
      case-study.md          # the only file of the project that may be committed
```

## Slug

A project slug matches `^[a-z0-9][a-z0-9-]{1,40}$`: lowercase letters, digits and hyphens, 2 to 41 characters. It describes the work, never the client (`bank-doc-extraction`, not the client name). Reject any other slug before opening a file.

## `fde-journal.yaml`

```yaml
author:
  name: "Jane Doe"                 # optional: how questions address the author; never written to out/
market: ""                         # who could recognise a customer, e.g. "the Italian enterprise market"
target_role: "Forward Deployed Engineer"  # the role the case studies are written for
output_language: en                # language of out/ files (ISO code)
max_words: 1200                    # hard cap for a case study, frontmatter and Mermaid excluded
```

Every field is optional. Defaults: empty `author.name` means "the author"; empty `market` means "people who know the customer's sector and region"; `target_role` defaults to "Forward Deployed Engineer"; `output_language` to `en`; `max_words` to 1200. The banned-word check only runs when `output_language` is `en`.

## `project.local.yaml`

```yaml
slug: example-project
client_real_name: "ACME S.p.A."                     # checked by the redaction script
client_public_description: "a large retailer"      # how the client appears in out/
period: "2023-03 / 2024-01"

sources:                     # every entry optional; at least one repo or document overall
  repos:
    - name: backend
      path: "~/work/clients/acme/acme-backend"     # local git repo, read in place
  proposal: ["~/Documents/clients/acme/proposal.pdf"]
  annex: ["~/Documents/clients/acme/technical-annex.docx"]
  extras: ["~/Documents/clients/acme/reviewed-prs.json"]

role_phases:
  - from: "2023-03"
    to: "2023-07"
    mode: hands-on           # hands-on | mixed | lead
    role: "Developer and architect"
    team_size: 3
    responsibilities: ""     # optional

my_git_identities: ["jane@company.example", "Jane D."]

notes: |
  Anything worth knowing that is not in the material.
```

Paths may be absolute, start with `~`, or be relative to the project folder. Sources are local only: the skill never clones or downloads anything. Anything inside `inputs/<kind>/` is used as well, and each folder in `inputs/repo/` counts as one repo.

## `redact.txt`

One sensitive term per line, matched case-insensitively and ignoring accents. Lines starting with `#` and blank lines are ignored. Terms shorter than 2 characters are ignored with a warning.

## `work/pseudonyms.tsv`

One replacement per line: the real term, a single tab, the replacement. No header. Lines starting with `#` are ignored. The real term is written exactly as it appears in the material, colons and spaces included.

```
ACME S.p.A.	a large retailer
Mario Rossi	the customer's head of operations
https://intranet.acme.example	an internal portal
```

The story-writer reads the existing file before writing, keeps every existing line and appends new ones, so replacements stay the same across runs.

## `work/sources.md`

One line per source: `- <kind> | <name> | <absolute path>`, where kind is `repo`, `proposal`, `annex` or `extras`. A final `## Missing` section lists configured sources that were not found.

## Claim tags

Every claim in `work/` carries a tag and a source:
- `[verified]`: backed by a file, commit, slide or annex section (cite it)
- `[inferred]`: deduced by a role, not confirmed
- `[from-me]`: stated by the author in `work/answers.md`
