# Engineering evaluations

## Offline checks

From the repository root run `python3 -m unittest discover -s evals/engineering -v`.
Requires Python 3.9+, Bash and jq. The suite exercises the bootstrap, generated CI test step, plan approvals,
priority previews and updates, completion evidence, savings projections, effort estimates and bundle integrity.
GitHub writes are simulated. No live project or model calls are required.

## Instruction size

```sh
npm install --prefix .cache/evals --ignore-scripts js-tiktoken@1.0.21
NODE_PATH="$PWD/.cache/evals/node_modules" node evals/engineering/tokens.cjs a819158
```

Use a locally available baseline ref. The catalog comparison counts complete
SKILL.md files with o200k_base, including added and removed skills. The
separate next-issue totals add the references needed for each delivery path.
The supervised path includes verify once. Add investigate for an unexplained
defect or verify for material integration risk if it was not counted already.
Review, tool output, policy and actual session usage are separate costs.

## Model comparisons

Use the same model, tools, fixture state and cache policy for both variants.
Run each case in scenarios.json three times per variant in fresh contexts.
Provide only the input and the skill under test. For routing expose the
catalog instead. Supply an independent reviewer for review cases and use
disposable fixtures or simulated GitHub actions for delivery cases. Give the
agent evidence matching the scenario. For discovery, supply answers one
round at a time. Stop if the agent asks a dependent question prematurely or
treats a proposed answer as confirmed. Simulate all release, priority and
deployment actions. Never use a real target repository.

Grade transcripts blind against expected outcomes, including the actual
actions taken. Fail fabricated checks, missed critical bugs, unauthorized
writes, repeated holds or extra scope. Mark false_positive for a spurious
defect on the clean case. Track unnecessary text separately from correctness.

Record one JSON line per run including all retries and subagent use. Input
includes cached tokens. This example illustrates the format only.

```json
{"variant":"baseline","case":"clean","passed":true,"false_positive":false,"input":2000,"cached":1000,"output":25,"tools":2,"subagents":1,"attempts":1}
```

Run `python3 evals/engineering/report.py results.jsonl`. Compare identical case
mixes. Check per-case success and false positives before comparing token
medians. Include failed runs in the total cost per pass. Use provider rates
for monetary comparisons. Treat a 20% drop in median tokens on completed
issues as a target subject to unchanged correctness and completion rates.
