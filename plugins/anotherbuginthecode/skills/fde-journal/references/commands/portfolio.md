# `portfolio`

Builds a cross-project overview from the finished, anonymized case studies.

1. **Preflight.** From the workspace, run `.fde-journal/bin/preflight.sh . portfolio`. It needs at least two `projects/*/out/case-study.md`. On `FAIL`, stop.
2. **Draft.** Run the `portfolio-synthesizer` role. It writes `.fde-journal/work/portfolio-draft.md`. That folder is ignored by git, so nothing leaves the machine before the checks.
3. **Anonymization review.** Run the `anonymizer` role on `.fde-journal/work/portfolio-draft.md`, in a fresh subagent. Tell it this is the portfolio: the sensitive terms are the union of every project's `redact.txt`, `work/pseudonyms.tsv` and "Sensitive terms found" sections, and the word cap is 500.
4. **Deterministic check.** Only when the anonymizer passes, run from the workspace:
   `.fde-journal/bin/check-output.pl --max-words 500 --project projects/<a> --project projects/<b> ... .fde-journal/work/portfolio-draft.md`
   Pass one `--project` for every folder in `projects/`.
5. **Loop.** On a FAIL, send the findings to `portfolio-synthesizer` and repeat steps 2 to 4 once. If it still fails, stop and show the findings.
6. **Promote.** Copy the draft to `portfolio/overview.md`.
7. **Reply** with the positioning line, the patterns found and the gaps. Don't commit: the user reviews first.
