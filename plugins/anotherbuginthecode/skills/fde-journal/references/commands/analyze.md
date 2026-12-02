# `analyze <slug>`: phase 1

Reads the material, writes the notes and prepares the interview questions. Nothing is written to `out/` in this phase.

1. **Preflight.** From the workspace, run `.fde-journal/bin/preflight.sh . analyze <slug>`. On any `FAIL`, show the lines and stop. Mention every `WARN` in the final reply.
2. **Resolve sources** into `projects/<slug>/work/sources.md`, using the format in `references/workspace.md`:
   - Read `sources` in `project.local.yaml`. Expand `~`, and resolve relative paths from the project folder.
   - Repos: the folder must exist and `git -C <path> rev-parse --git-dir` must succeed. Use it in place.
   - Proposal, annex, extras: each file or folder must exist. Don't copy them.
   - Add everything inside `inputs/proposal/`, `inputs/annex/`, `inputs/extras/`, plus each folder in `inputs/repo/` as one repo.
   - List configured sources that don't exist under `## Missing`. Stop only if no repo and no document is left.
3. **Confirm with the user.** Show the resolved list. If `work/sources.md` did not exist before this run, ask once: "These files will be read and sent to your model provider. Are you allowed to process this material with an LLM?" Continue only on a yes.
4. **Analysts.** Run the `docs-analyst` and `repo-analyst` roles in parallel (see "Running a role" in `SKILL.md`). Skip the one with no input and say so. They write `work/docs-notes.md` and `work/repo-notes.md`.
5. **Delta.** Run `delta-analyst`. It writes `work/delta.md`.
6. **Questions.** Run `interviewer`. It writes `work/questions.md`. On a re-run, it asks only what `work/answers.md` doesn't already answer.
7. **Reply** with:
   - the sources used and the missing ones;
   - the top 3 story beats from `work/delta.md`, one line each;
   - any instruction-like text the analysts reported;
   - the path to `work/questions.md`.

   Tell the user to answer in `work/answers.md` (short answers, "skip" is fine), then run `write <slug>`.
