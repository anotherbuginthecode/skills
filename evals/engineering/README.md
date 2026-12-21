# Engineering evaluations

## Offline checks

From the repository root run `python3 -m unittest discover -s evals/engineering -v`.
Requires Python 3.9+, Bash and jq. The setup tests use temporary directories and
local stand-ins for gh and git. They validate commands and files, without
checking live Projects API compatibility or model behavior.

## Instruction size

```sh
npm install --prefix .cache/evals --ignore-scripts js-tiktoken@1.0.21
NODE_PATH="$PWD/.cache/evals/node_modules" node evals/engineering/tokens.cjs a819158
```

Use a locally available baseline ref. The catalog comparison counts complete
SKILL.md files with o200k_base, including added and removed skills. The
separate next-issue totals add the references needed for each delivery path.
Both exclude reviewer invocations, tool results and repository policy from
the delivery path. Measure actual session usage separately.

## Model comparisons

Use the same model, tools, fixture state and cache policy for both variants.
Run each case in scenarios.json three times per variant in fresh contexts.
Provide only the input and the skill under test. For routing expose the
catalog instead. Supply an independent reviewer for review cases and use
disposable fixtures or simulated GitHub actions for delivery cases. Give the
agent evidence matching the scenario. Never use a real target repository.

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
