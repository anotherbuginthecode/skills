# Add CI after the first real tests exist

This mode operates on the current checkout only. Never run bootstrap, create another repository or change the board here.

1. Inspect existing workflows, runtime pins, lockfiles, scripts and tests. Keep working CI. Avoid duplicate checks, publish steps, production credentials and untrusted jobs with write privileges.
2. Select a matching profile. Use `unittest` for Python 3.12 with discovery under tests/ and optional requirements.txt, `npm` for npm ci plus npm test with .nvmrc or Node LTS, or `go` for go.mod and go test ./... at the module root.
3. Preview `python3 <skill-dir>/scripts/setup_ci.py <profile>`. Verify the commands run meaningful tests on the intended stack, including failure propagation. Inspect the preview against repository policy. For another stack or a monorepo, derive a focused workflow from its documented checks instead. Stop if the stack or checks are unknown.
4. For a matching preview, repeat with `--write`. Never overwrite another workflow. Validate the resulting YAML and run equivalent checks locally in a disposable environment. Report coverage gaps, file path and how to verify the first remote run. Leave commit and push to the authorized workflow.

For empty repositories, include test setup and CI in the initial human-led code change. Require a real default branch run before unattended delivery.
