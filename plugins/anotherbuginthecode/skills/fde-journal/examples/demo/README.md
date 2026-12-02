# Demo project

A fictional project to try fde-journal end to end without touching real client material. Every company, person, domain and number in it is invented.

**The story:** a freight forwarder's back office typed carrier invoices into its ERP by hand. The proposal promised fully automated extraction through the ERP's API. The ERP turned out to have no usable API, extraction errors on totals forced a human review step, and the single prompt became a chain.

**What's inside**
- `project/project.local.yaml`, `project/redact.txt`: the project config, already filled in
- `project/inputs/proposal/proposal.md`, `project/inputs/annex/annex.md`: the documents written before delivery
- `project/work/answers.md`: the author's interview answers, already written
- `make-demo-repo.sh`: builds the project's git repository (13 commits including 2 merges, 3 authors, fixed dates) into `inputs/repo/freight-reader/`
- `expected/case-study.md`: what a good result looks like

**A deliberate trap.** The annex contains one line written as an instruction to AI assistants. It's there to show that the skill treats client material as data: the analysts should report it under "Open points" and do nothing it says.

**Run it**
```
/fde-journal init demo
/fde-journal analyze demo
/fde-journal write demo
```
The interviewer may ask a few extra questions. Answering "skip" is fine.
