#!/usr/bin/env python3
"""Add a test workflow to an initialized checkout. Never push or replace a file."""
import argparse
import json
from pathlib import Path

PROFILES = ("unittest", "npm", "go")
WORKFLOW = Path(".github/workflows/ci.yml")

HEADER = """name: CI
'on': [push, pull_request]
permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
"""


def render(profile):
    if profile == "npm":
        package = json.loads(Path("package.json").read_text())
        test = package.get("scripts", {}).get("test", "").strip()
        if not Path("package-lock.json").is_file() or not test or "no test specified" in test:
            raise ValueError("Require package-lock.json and a real npm test script")
        version = "node-version-file: .nvmrc" if Path(".nvmrc").is_file() else "node-version: lts/*"
        return HEADER + f"""      - uses: actions/setup-node@v4
        with:
          {version}
      - run: npm ci
      - run: npm test
"""
    if profile == "go":
        if not Path("go.mod").is_file() or not any(Path(".").rglob("*_test.go")):
            raise ValueError("Require go.mod and Go tests")
        return HEADER + """      - uses: actions/setup-go@v5
        with:
          go-version-file: go.mod
          cache: false
      - run: go test ./...
"""
    if not any(Path("tests").rglob("test*.py")):
        raise ValueError("Require a unittest suite under tests/")
    install = "      - run: python -m pip install -r requirements.txt\n" if Path("requirements.txt").is_file() else ""
    return HEADER + """      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
""" + install + """      - name: Run unittest suite
        run: |
          python3 - <<'PY'
          import unittest
          suite = unittest.defaultTestLoader.discover("tests")
          result = unittest.TextTestRunner(verbosity=2).run(suite)
          if result.testsRun <= len(result.skipped):
              raise SystemExit("No tests ran")
          raise SystemExit(not result.wasSuccessful())
          PY
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("--write", action="store_true", help="Create the workflow after preview")
    args = parser.parse_args()
    try:
        workflow = render(args.profile)
    except (OSError, ValueError, AttributeError) as error:
        parser.error(str(error))
    if not args.write:
        print(workflow, end="")
        return
    if WORKFLOW.is_file() and WORKFLOW.read_text() == workflow:
        print(f"Already configured: {WORKFLOW}")
        return
    if WORKFLOW.exists() or WORKFLOW.with_suffix(".yaml").exists():
        parser.error("Existing CI differs. Review it in place.")
    WORKFLOW.parent.mkdir(parents=True, exist_ok=True)
    with WORKFLOW.open("x") as output:
        output.write(workflow)
    print(f"Created {WORKFLOW}. Verify the first GitHub Actions run before enabling auto merge.")


if __name__ == "__main__":
    main()
