#!/usr/bin/env python3
"""Load the dev-journal config, fill in defaults, and report problems.

The config file is $DEV_JOURNAL_CONFIG if set, otherwise
<claude config dir>/dev-journal/config.json, where the Claude config dir is
$CLAUDE_CONFIG_DIR or ~/.claude. See references/config.md for the schema.

Prints the resolved config as JSON with three extra keys:
  _path      the config file path (where setup should write it)
  _exists    whether the file was found
  _warnings  problems the user should hear about

Exit codes: 0 always, unless the file exists but is not valid JSON (1).
"""
from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

DEFAULTS = {
    "version": 1,
    "destination": "chat",
    "language": "auto",
    "file": {"path": "~/dev-journal/"},
    "notion": {"database_id": None, "data_source_id": None, "url": None, "parent_page": None},
    "content": {"enabled": True, "profile_files": [], "instructions": ""},
    "retro_questions": [
        "What broke?",
        "What did I decide, and why?",
        "What did I explain or ask more than once?",
        "Which number surprised me?",
        "What would I tell myself a month ago?",
    ],
}
DESTINATIONS = {"notion", "file", "chat"}


def config_path() -> Path:
    env = os.environ.get("DEV_JOURNAL_CONFIG")
    if env:
        return Path(env).expanduser()
    claude_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude").expanduser()
    return claude_dir / "dev-journal" / "config.json"


def merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = value
    return out


def expand(path: str) -> str:
    keep_slash = path.endswith(("/", os.sep))
    full = str(Path(os.path.expandvars(path)).expanduser())
    return full + os.sep if keep_slash and not full.endswith(os.sep) else full


def main() -> None:
    path = config_path()
    warnings: list[str] = []
    user: dict = {}
    if path.is_file():
        try:
            user = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            print(f"{path} is not valid JSON: {err}", file=sys.stderr)
            sys.exit(1)

    cfg = merge(DEFAULTS, user)

    if cfg["destination"] not in DESTINATIONS:
        warnings.append(f"destination '{cfg['destination']}' is not one of notion, file, chat; using chat")
        cfg["destination"] = "chat"

    if cfg["file"].get("path"):
        cfg["file"]["path"] = expand(cfg["file"]["path"])

    if user.get("content_repo"):
        warnings.append(
            "content_repo is no longer read; list the files that define your audiences, "
            "formats, and themes in content.profile_files instead"
        )

    profiles = []
    for p in cfg["content"].get("profile_files") or []:
        full = expand(p)
        profiles.append(full)
        if not Path(full).is_file():
            warnings.append(f"content profile file not found: {full}")
    cfg["content"]["profile_files"] = profiles

    if not isinstance(cfg["retro_questions"], list):
        warnings.append("retro_questions must be a list; using the defaults")
        cfg["retro_questions"] = DEFAULTS["retro_questions"]

    cfg["_path"] = str(path)
    cfg["_exists"] = path.is_file()
    cfg["_warnings"] = warnings
    print(json.dumps(cfg, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
