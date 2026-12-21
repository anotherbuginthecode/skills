"""Summarize manually graded model runs from JSON Lines, including failed attempts."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import median


def summarize(rows):
    passed = [r for r in rows if r["passed"]]
    total = sum(r["input"] + r["output"] for r in rows)
    negatives = sum(r["case"] == "clean" for r in rows)
    return {
        "runs": len(rows),
        "passed": len(passed),
        "success_rate": len(passed) / len(rows),
        "clean_false_positive_rate": (
            sum(r["false_positive"] for r in rows if r["case"] == "clean") / negatives
            if negatives else None
        ),
        "median_tokens_passed": median(r["input"] + r["output"] for r in passed) if passed else None,
        "tokens_per_pass_including_failures": total / len(passed) if passed else None,
        **{k: sum(r[k] for r in rows) for k in ("input", "cached", "output", "tools", "subagents", "attempts")},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    cases = {s["id"] for s in json.loads(Path(__file__).with_name("scenarios.json").read_text())}
    groups = defaultdict(list)
    for line in args.results.read_text().splitlines():
        r = json.loads(line)
        if r["case"] not in cases or r["cached"] > r["input"]:
            parser.error(f"Invalid record for {r['case']}")
        groups[r["variant"]].append(r)
    for variant, rows in groups.items():
        by_case = {case: summarize([r for r in rows if r["case"] == case])
                   for case in sorted({r["case"] for r in rows})}
        print(json.dumps({"variant": variant, "all": summarize(rows), "cases": by_case}, indent=2))


if __name__ == "__main__":
    main()
