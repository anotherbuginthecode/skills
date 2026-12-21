#!/usr/bin/env python3
"""Resolve workflow roles once for setup and repository templates."""
import argparse
import json
import re
from pathlib import Path

DEFAULTS = Path(__file__).resolve().parents[1] / "references/default-skills.json"
ROLES = {"review": "Code review", "next_issue": "Board delivery"}


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", value):
        raise ValueError(f"Invalid name {value!r}")
    return value


def resolve(config):
    defaults = json.loads(DEFAULTS.read_text())
    roles = config.get("workflow_skills", defaults)
    if not roles.get("review"):
        raise ValueError("A reviewer is required")
    # Earlier configs named the executor. Never enable a disabled role or
    # silently replace an external workflow with different merge semantics.
    if "task_to_pr" in roles:
        if "next_issue" in roles:
            raise ValueError("Configure only next_issue, not both delivery roles")
        old = roles["task_to_pr"]
        if old.get("enabled") is True:
            source = old["source"]
            bundle = defaults["next_issue"]["source"]
            bundled = source["type"] == "marketplace" and {**bundle, **source} == bundle
            if old["name"] != "task-to-pr" or not (bundled or source["type"] == "global"):
                raise ValueError("Custom delivery provider requires explicit next_issue configuration")
            roles = {**roles, "next_issue": {**old, "name": "next-issue"}}
    commands, steps = {}, []
    for key in ROLES:
        role = roles.get(key, {})
        if key == "next_issue" and role.get("enabled") is not True:
            continue
        name = identifier(role["name"])
        if key == "next_issue" and name != "next-issue":
            raise ValueError("Use next-issue for board delivery")
        source = role["source"]
        kind = source["type"]
        if kind == "marketplace":
            repo = source["marketplace"]
            owner, repository = repo.split("/")
            identifier(owner)
            identifier(repository)
            # Old configs for this bundle stored only the repository.
            known = defaults["review"]["source"]
            if repo == known["marketplace"]:
                source = {**known, **source}
            plugin = identifier(source["plugin"])
            marketplace = identifier(source["marketplace_name"])
            steps.extend([f"/plugin marketplace add {repo}", f"/plugin install {plugin}@{marketplace}"])
            name = f"{plugin}:{name}"
        elif kind == "npx":
            package = source["package"]
            if not re.fullmatch(r"(@[\w.-]+/)?[\w][\w.-]*(@[\w.-]+)?", package):
                raise ValueError("Invalid npx package")
            steps.append(f"npx {package}")
        elif kind in ("local", "global"):
            steps.append(f"Verify /{name} is already installed ({kind}).")
        else:
            raise ValueError("Unknown skill source")
        commands[key] = name
    return commands, list(dict.fromkeys(steps))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    try:
        commands, steps = resolve(json.loads(args.config.read_text()))
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        parser.error(f"Invalid workflow configuration ({error})")
    lines = ["# One-time setup", ""]
    lines += [f"- {ROLES[k]} uses `/{v}`" for k, v in commands.items()]
    if "next_issue" in commands:
        prefix = commands["next_issue"].removesuffix("next-issue")
        lines.append(f"- Delivery uses `/{prefix}investigate` for unexplained bugs and `/{prefix}verify` for independent checks.")
    else:
        lines.append("- Board delivery is disabled.")
    lines += ["", "Run once per machine.", ""] + [f"    {step}" for step in steps]
    args.dest.write_text("\n".join(lines) + "\n")
    print(json.dumps(commands))


if __name__ == "__main__":
    main()
