![anotherbuginthecode skills — Bauhaus-inspired geometric banner](assets/cover.png)

# Skills for Claude Code and Codex

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Test a product idea, diagnose a bug or review a pull request. With GitHub Projects, `/next-issue` can take one ready issue through implementation, independent review, CI and merge.

[Install](#install) · [SDLC](#engineering-workflow) · [Estimates](#estimating-savings-and-effort) · [Board setup](#set-up-once) · [Priorities](#priorities-and-readiness) · [Delivery](#one-issue-per-invocation) · [Definition of Done](#what-counts-as-done) · [Release](#release-and-validation) · [All skills](#available-skills)

## Engineering workflow

Start at the first unanswered question. Use one skill independently or follow a change through the software development lifecycle (SDLC). Only board delivery needs the full [GitHub setup](#set-up-once).

### A feature from discovery to rollout

> Support wants saved filters. Every time an operator opens a ticket and goes back to the queue, they have to rebuild the same filter.

1. **Find the need.** [`/discover`](skills/engineering/discover/SKILL.md) asks whether filters must survive a new session. If Back is the only problem, restoring the previous view may be enough. Measure how often operators reapply filters today and agree on a target and time window.
2. **Define the behavior.** [`/design`](skills/engineering/design/SKILL.md) records the proposal in `docs/queue-filters/design.md`. To test acceptance criterion `AC-1`, filter by “Open”, visit a ticket and press Back. The queue must still show only open tickets.
3. **Challenge the proposal.** [`/architecture-review`](skills/engineering/architecture-review/SKILL.md) checks failure cases independently. What happens if an operator loses access to the queue while viewing a ticket?
4. **Break down the work.** If the approved design needs several PRs, [`/plan`](skills/engineering/plan/SKILL.md) splits it into tasks. Carry `AC-1` and its browser test into the relevant issue. The plan stays in chat unless you ask to publish issues.
5. **Choose what comes next.** [`/prioritize`](skills/engineering/prioritize/SKILL.md) weighs time lost rebuilding filters against other ready work. A production incident affecting the queue may take precedence.
6. **Deliver one issue.** [`/next-issue`](skills/engineering/next-issue/SKILL.md) implements the change, tests Back in a browser and opens a linked PR. [`/review`](skills/engineering/review/SKILL.md) checks the diff. When required, [`/verify`](skills/engineering/verify/SKILL.md) independently exercises `AC-1` on the same revision.
7. **Release and measure.** [`/release`](skills/engineering/release/SKILL.md) checks the candidate and prepares rollout and rollback steps. After deployment, compare repeated filtering with the baseline over the agreed window. If operators still rebuild filters, bring the evidence back to discovery.

<details>
<summary>Try the discovery interview without changing files or tickets</summary>

```text
/discover Support wants saved filters for the ticket queue
```

The agent checks available evidence, groups independent questions into rounds and recommends an answer to each. It waits for your confirmation of the brief. The next step can be a design, a small experiment or a decision to stop.

</details>

### Estimating savings and effort

[`/estimate`](skills/productivity/estimate/SKILL.md) is a productivity skill. Use it on its own or after discovery. Describe the use case, current drivers and savings target in plain language. No project or GitHub setup is required.

```text
/estimate We triage 1,200 requests a month at 10 minutes each.
Can we cut hands-on time by 40% per month by month six?
Estimate the pilot and rollout effort separately.
```

The baseline is 200 hours a month. The target requires saving 4 minutes per request on average. A pilot can measure eligibility, uptake, time retained and exception handling to test that target.

In the [sample report](skills/productivity/estimate/examples/triage.md), 80% of requests qualify, 75% of those use the new flow and each attempt saves 6 minutes on average. That frees **72 hours against a target of 80**. Adoption would need to reach 800 of 960 eligible cases.

The five questions cover baseline, coverage, performance, economics and [validation](skills/productivity/estimate/references/validation.md). The [calculator](skills/productivity/estimate/references/model.md) compares capacity with actual spending, projects cash flow and finds the minimum performance for break-even. [Three-point PERT estimates](skills/productivity/estimate/references/effort.md) separate delivery effort, calendar time and commercial pricing.

### Other starting points

- **An unexplained failure** — [`/investigate #42`](skills/engineering/investigate/SKILL.md) compares a failing case with a control or traces the cause. During delivery, an unexplained defect needs a `CONFIRMED` diagnosis before edits.
- **An unfamiliar system** — [`/architecture`](skills/engineering/architecture/SKILL.md) documents the implemented system in `ARCHITECTURE.md`. Use [`/audit reliability`](skills/engineering/audit/SKILL.md) to identify risks across the codebase.
- **A focused refactor** — [`/improve src/queue`](skills/engineering/improve/SKILL.md) simplifies code while preserving behavior. Run `/review` in a fresh context to challenge the diff.

## Install

Examples use short commands. Choose one installation method per agent to avoid duplicate commands.

### Claude Code plugin

```text
/plugin marketplace add anotherbuginthecode/skills
/plugin install anotherbuginthecode@anotherbuginthecode
```

The plugin includes the engineering skills, the savings calculator and both journals. Prefix commands with `/anotherbuginthecode:`, as in `/anotherbuginthecode:discover`.

### Codex and other agents

```sh
git clone https://github.com/anotherbuginthecode/skills
cd skills
python3 scripts/install_global.py --dry-run
python3 scripts/install_global.py
```

The [installer](scripts/install_global.py) links local engineering and productivity skills into `~/.agents/skills` and `~/.claude/skills`. Use `$discover` in Codex or `/discover` in Claude Code. Install the [journals](#available-skills) separately.

<details>
<summary>Manage global installations</summary>

Keep the checkout in place. Edits take effect immediately. Rerun the installer after adding, renaming or removing skills. Use `--status` to inspect links, `--target ~/.cursor/skills` to add another directory or `--uninstall` to remove links managed by this checkout. Unrelated files and links stay untouched.

</details>

## GitHub Projects

### Set up once

Use Git, Bash, Python 3.9+, `jq` and an authenticated `gh` with repository and Projects access.

- **New personal repository** — Run [`/new-project`](skills/engineering/new-project/SKILL.md) from the parent directory. It creates a private repository by default, templates, labels and a linked Projects v2 board. Follow the generated `SETUP.md`.
- **Existing repository** — Run [`/project-board`](skills/engineering/project-board/SKILL.md) in the checkout. It reuses an open linked board when possible. Check its statuses and reconcile your `AGENTS.md` with the [board conventions](skills/engineering/new-project/assets/AGENTS.md.template).

Before the first delivery, make sure the agent reads `AGENTS.md`. Claude Code can import it with `@AGENTS.md` in `CLAUDE.md`. Configure the [delivery and independent review roles](skills/engineering/new-project/references/roles.md). Organization repositories must name a trusted approver in `AGENTS.md`.

Start with a clean worktree and a passing CI run on the default branch. For a new project, add real tests in the first human-led change. [`/new-project --ci`](skills/engineering/new-project/references/ci.md) can prepare CI for Python `unittest`, npm or Go in an existing checkout. Missing CI blocks delivery unless repository policy explicitly defines local proof.

### Priorities and readiness

**Ready** means one bounded outcome, observable acceptance criteria, a feasible way to prove them, settled decisions and merged prerequisites marked Done. Each issue needs exactly one `area:*` and one `autonomy:*` label. Changes to trust boundaries, data integrity, deployment or irreversible behavior require a reviewed design and supervised delivery.

`/prioritize backend` recommends an order with evidence and tradeoffs. It leaves the board unchanged.

- **P0** — Immediate material harm or a verified hard deadline.
- **P1** — The next valuable outcome or a prerequisite that unlocks it.
- **P2** — Work that can wait.

To save the recommendation, run `/prioritize backend --apply`. It can create the optional **Priority** field and update ready **Todo** issues in scope. It preserves manual overrides, labels, status and dependencies.

A blocked P0 stays blocked. When assigning new work, `/next-issue` reads the saved priorities in that order, then considers unranked items. The lowest issue number wins ties or determines the order when no compatible field exists.

### One issue per invocation

> **Merge permissions** — Explicitly invoking `/next-issue` authorizes a squash merge of the selected `autonomy:auto` issue once all checks pass. Use `--no-merge` to keep the PR open for a human. The choice is recorded on the issue and survives restarts.

```text
/next-issue #42 --no-merge
```

This targets only `#42`. If it is ineligible, the agent reports why. Each run handles at most one issue, one branch and one PR. Use a fresh context per run and the same GitHub account across resumes.

| Command | Selection |
| --- | --- |
| `/next-issue` | Resume eligible work in review, in progress or with an approved plan before selecting a ready Todo. |
| `/next-issue backend` | Restrict selection to `area:backend`. |
| `/next-issue #42` | Target one issue and apply the usual readiness and merge rules. |
| `/next-issue --resume` | Resume existing work only. Never start a Todo. |

### Human approval

The board tracks **Todo → In Progress → In Review → Done**. A hold moves the issue to **Needs human**, adds `needs-human` and records the action required.

1. For `autonomy:supervised` work, the agent posts a plan and pauses. After the latest plan and scope changes, the owner or designated approver posts a new, unedited issue comment containing exactly `Approved`.
2. Run `/next-issue #42` again. The agent checks the approval, clears that plan hold and resumes. A change in scope can require a new approval.
3. After successful checks, supervised and `--no-merge` PRs stop at `Ready to merge`. A human reviews and merges the PR, clears the hold and confirms Done.

A human resolves technical holds, removes `needs-human` and restores the appropriate board status. Each run ends with one `LOOP_STATUS` value — `DONE`, `EMPTY`, `NEEDS_HUMAN` or `BLOCKED`. See the [delivery rules](skills/engineering/next-issue/SKILL.md) for when each applies.

### What counts as done

**Before merge**, every PR needs focused tests, current documentation, an independent `Approve`, passing checks, required GitHub approvals and no unresolved findings.

**Independent verification** is mandatory for supervised work, material integration risks and any case required by repository policy. `/verify` must return `PASS` against the acceptance criteria. One independent reviewer can perform both checks and must record separate verdicts. Refresh evidence whenever the base or head commit changes.

**Done** requires a verified merge into the default branch and the linked issue closed as completed. After an automatic merge the [completion check](skills/engineering/next-issue/scripts/check_done.py) matches the merged PR against the reviewed commits before the agent sets and confirms Done on the board.

## Release and validation

`/release --dry-run` checks the candidate without creating files, tags or releases. It returns `READY`, `NOT_READY` or `BLOCKED`. Only `/release <version> --publish` requests publication, which requires a `READY` candidate and separate permission. Deployment needs its own authorization.

| Milestone | Evidence |
| --- | --- |
| Released | Published version and artifacts match the intended commit. |
| Deployed | The target environment runs that revision and passes health checks. |
| Validated | The agreed user outcome meets the target over the observation window. |

Keep this evidence in the release, environment and product measurements. The board needs no extra status labels. Use the [rollout checklist](skills/engineering/release/references/rollout.md) to watch for regressions and the [incident guide](skills/engineering/investigate/references/incident.md) when something breaks. Turn regressions into tests and recurring agent mistakes into evaluation cases.

## Available skills

The plugin bundles the engineering workflow and `/estimate` with [dev-journal](https://github.com/anotherbuginthecode/dev-journal) for daily work logs and [fde-journal](https://github.com/anotherbuginthecode/fde-journal) for anonymized project case studies.

<details>
<summary>Show all plugin commands, arguments and descriptions</summary>

<!-- SKILLS_TABLE:START - generated by scripts/sync_plugins.py, do not edit by hand -->

### Engineering

| Skill | Description | How to use |
| --- | --- | --- |
| `architecture` | Create or refresh root ARCHITECTURE.md from verified implementation. Use design for proposed behavior. | `/anotherbuginthecode:architecture [repository or existing ARCHITECTURE.md]` |
| `architecture-review` | Review a proposed design, RFC, ADR or technical issue before implementation for material risks and missing decisions. | `/anotherbuginthecode:architecture-review [proposal, design, RFC, ADR or issue]` |
| `audit` | Assess the health of an existing codebase or subsystem. Use for technical debt and maintenance priorities across revisions. Use review for one diff. | `/anotherbuginthecode:audit [architecture \| security \| performance \| dependencies \| maintainability \| testing \| documentation \| reliability] [scope]` |
| `design` | Propose a feature or system change when consequential product or technical decisions remain. Use architecture for implemented systems. | `/anotherbuginthecode:design <feature, problem or brief>` |
| `discover` | Interview the user to test a product idea, customer request or problem before committing to a solution. Use design for settled outcomes. | `/anotherbuginthecode:discover <idea, feedback or problem>` |
| `improve` | Simplify existing code while preserving behavior. Use for focused refactoring, duplication, naming or dead code. | `/anotherbuginthecode:improve [files, diff or focus]` |
| `investigate` | Diagnose a bug, regression, failing test or incident with evidence before proposing a fix. Use when the cause is unknown. | `/anotherbuginthecode:investigate <issue, symptom, failing test, trace or incident>` |
| `new-project` | Bootstrap a new GitHub repository with policy, templates, labels and a linked Projects v2 board, or add CI to an initialized checkout. Explicit use only. | `/anotherbuginthecode:new-project [repo name, short description \| --ci]` |
| `next-issue` | Deliver one GitHub issue. Explicit invocation permits squash merge for auto issues unless --no-merge is set. | `/anotherbuginthecode:next-issue [area \| #issue] [--resume] [--no-merge]` |
| `plan` | Split an approved design or decided brief into ordered, independently verifiable tasks. Publish tickets only on explicit request. Skip for a single coding task. | `/anotherbuginthecode:plan <design, brief, issue, or request>` |
| `prioritize` | Rank an existing backlog by user impact, urgency and dependencies. Recommend the next ready issue. Use plan to create tasks. | `/anotherbuginthecode:prioritize [goal, area or milestone] [--apply]` |
| `project-board` | Set up labels and a GitHub Projects v2 board for an existing repository. Explicit use only. | `/anotherbuginthecode:project-board [linked project URL]` |
| `release` | Assess a release candidate, prepare version and notes, or explicitly publish a verified version. Default to read-only readiness checks. | `/anotherbuginthecode:release [version] [--dry-run \| --publish]` |
| `review` | Read-only, independent review of code, diffs, commits or PRs for defects and missing proof. For proposals use architecture-review. | `/anotherbuginthecode:review [diff, branch, commit, PR, or file path]` |
| `verify` | Independently check observable behavior against acceptance criteria on a specific revision. Use for acceptance testing, critical changes and integration proof. | `/anotherbuginthecode:verify <issue, PR, design, feature or revision>` |

### Productivity

| Skill | Description | How to use |
| --- | --- | --- |
| [`dev-journal`](https://github.com/anotherbuginthecode/dev-journal) | Turns today's Claude Code sessions in the current folder (or one session, a past day, or every project) into a dev-journal entry - what was sought, what was achieved, what was learned, dead ends, and ideas for posts, blogs, and further exploration - and saves it to Notion, a local .md/.txt file, or the chat. Reads Claude Code transcripts only. Invoked explicitly via /dev-journal, not triggered automatically. | `/anotherbuginthecode:dev-journal [today\|session\|YYYY-MM-DD\|setup\|config] [--to notion\|file:<path>\|chat] [--all-projects]` |
| `estimate` | Build a business case from a use case, current drivers and savings target. Quantify coverage, time and cash savings, break-even, ROI, PERT effort and a quote. | `/anotherbuginthecode:estimate <use case, current drivers and savings target>` |
| [`fde-journal`](https://github.com/anotherbuginthecode/fde-journal) | Use when the user asks to turn a past client project into a case study, write an anonymized portfolio entry from a repo and its proposal, prepare interview stories or CV bullets from past delivery work, or runs /fde-journal init, analyze, write, portfolio or status. Reads the proposal, technical annex and git history, interviews the user about what the material can't say, and writes a short Forward Deployed Engineer case study that passes an independent anonymization review and a deterministic redaction check before it reaches out/. | `/anotherbuginthecode:fde-journal init [slug\|demo] \| analyze <slug> \| write <slug> \| portfolio \| status` |

Linked skills live in their own repository, with its own docs, examples, and tests.

<!-- SKILLS_TABLE:END -->

</details>

## Upgrading existing projects

<details>
<summary>Move an existing installation or project to 0.10.0</summary>

Update the Claude Code plugin or refresh the checkout and rerun `python3 scripts/install_global.py`. The installer removes stale links managed by this repository. Keep the existing repository, board and approval restrictions.

- **Before 0.6.0** — Switch from the old plugin name with the commands below.

  ```text
  /plugin marketplace update anotherbuginthecode
  /plugin uninstall anotherbuginthecode-skills@anotherbuginthecode
  /plugin install anotherbuginthecode@anotherbuginthecode
  ```

- **Before 0.8.0** — Replace `/task-to-pr` with `/next-issue` in `AGENTS.md` and `SETUP.md`, preserving the plugin prefix where used. Remove batch and stacked PR requirements. Add `--no-merge` to retain manual merging.
- **Board policy** — Compare the [current template](skills/engineering/new-project/assets/AGENTS.md.template) with local readiness, verification and merge rules. Allow the agent to clear only the corresponding plan hold after verified approval. Existing labels suffice.
- **Custom installations** — Check that `next-issue` can load `investigate` and `verify` from the same provider. Saved bootstrap configs use `workflow_skills.next_issue`. The generator accepts the old `task_to_pr` key for bundled and global defaults. In a custom role set, omitted or disabled delivery stays disabled. See [role options](skills/engineering/new-project/references/roles.md).

</details>

## Maintaining the skills

Edit [`skills/<category>/<name>/`](skills/) for local skills. To update a journal, pin its full commit SHA in [`external-skills.json`](external-skills.json). The sync script caches external checkouts in `.cache/external/` and reports a comparison link when a pin changes. It skips `skills/deprecated/` and `skills/in-progress/`.

```sh
python3 scripts/sync_plugins.py
python3 -m unittest discover -s evals
```

The [sync script](scripts/sync_plugins.py) rebuilds `plugins/anotherbuginthecode/`, `.claude-plugin/marketplace.json` and the command table above. Make changes at the source so they survive regeneration. See [Engineering evaluations](evals/engineering/README.md) and [Productivity evaluations](evals/productivity/README.md) for test scenarios.

## License

This collection is available under the [MIT License](LICENSE). The plugin includes the license and [third-party notices](THIRD_PARTY_NOTICES.md). Keep the applicable notices when redistributing skills.

## Credits

Alessandro Mangone ([@anotherbuginthecode](https://github.com/anotherbuginthecode)) maintains this collection.

`architecture`, `architecture-review`, `design`, `improve`, `plan` and the delivery steps in `next-issue` adapt [owainlewis/blueprint](https://github.com/owainlewis/blueprint). Matt Pocock’s [grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) inspired the discovery interview.
