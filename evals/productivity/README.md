# Productivity evaluations

Run `python3 -m unittest discover -s evals/productivity -v` from the repository root with Python 3.9+. The offline suite checks baseline and scenario arithmetic, adoption, break-even, cash flow, effort, pricing, CLI behavior and bundle consistency.

For behavioral evaluation, supply each input in [scenarios.json](scenarios.json) in a fresh session with the installed skill. Withhold the expected answers. Check units, input provenance, the decision and what remains unknown. Reject invented benchmarks or quoting capacity value as cash without supporting evidence. The offline suite does not evaluate model responses.
