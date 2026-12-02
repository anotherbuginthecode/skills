# `write <slug>`: phase 2

Writes the case study and promotes it to `out/` only after both checks pass.

1. **Preflight.** From the workspace, run `.fde-journal/bin/preflight.sh . write <slug>`. On any `FAIL`, show the lines and stop.
2. **Draft.** Run the `story-writer` role. It writes `work/draft.md` and updates `work/pseudonyms.tsv`.
3. **Anonymization review.** Run the `anonymizer` role on `projects/<slug>/work/draft.md`, always in a fresh subagent (see `SKILL.md`). It returns `RESULT: PASS` or `RESULT: FAIL`.
4. **Deterministic check.** Only when the anonymizer passes, run from the workspace:
   `.fde-journal/bin/check-output.pl --project projects/<slug> projects/<slug>/work/draft.md`
   Exit code 1 counts as a FAIL. Its findings join the anonymizer's blocking list.
5. **Loop.** On a FAIL from step 3 or 4, send the blocking findings back to `story-writer` and repeat steps 2 to 4. After 2 failed loops, stop and show the user the blocking findings. Never promote a failing draft.
6. **Promote.** When both checks pass, copy `work/draft.md` to `out/case-study.md`, unchanged.
7. **Reply** with:
   - the word count (`.fde-journal/bin/check-output.pl --count projects/<slug>/out/case-study.md`);
   - the story beats used;
   - the claims dropped because they stayed `[inferred]`;
   - the anonymizer's minor findings.

   Tell the user to review `out/case-study.md` before committing it. Don't commit.
