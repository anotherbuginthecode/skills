#!/usr/bin/env python3
"""Read the current repo's supervised issue and classify its latest hold."""
import argparse
import json
import subprocess

QUERY = """
query($owner: String!, $name: String!, $number: Int!) {
  viewer { login }
  repository(owner: $owner, name: $name) {
    owner { login __typename }
    issue(number: $number) {
      lastEditedAt
      comments(last: 100) {
        pageInfo { hasPreviousPage }
        nodes { author { login } body createdAt lastEditedAt }
      }
    }
  }
}
"""


def status(data, designated=None):
    repo = data["repository"]
    owner = repo["owner"]
    approver = designated or (owner["login"] if owner["__typename"] == "User" else None)
    if not approver:
        return "HOLD"
    issue = repo["issue"]
    comments = issue["comments"]
    viewer = data["viewer"]["login"].lower()
    for comment in reversed(comments["nodes"]):
        body = comment["body"].strip()
        author = (comment["author"] or {}).get("login", "").lower()
        if author != viewer:
            continue
        if body.endswith(("Ready to merge", "Human action required")):
            return "HOLD"
        if body.endswith("Awaiting plan approval"):
            break
    else:
        return "HOLD" if comments["pageInfo"]["hasPreviousPage"] else "PLAN"

    plan_time = comment["lastEditedAt"] or comment["createdAt"]
    if issue["lastEditedAt"] and issue["lastEditedAt"] >= plan_time:
        return "PLAN"
    for reply in reversed(comments["nodes"]):
        if reply["createdAt"] <= plan_time:
            break
        if (reply["author"] or {}).get("login", "").lower() == approver.lower():
            if reply["body"].strip() == "Approved" and not reply["lastEditedAt"]:
                return "RESUME"
            return "WAIT"
    return "WAIT"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issue", type=int)
    parser.add_argument("--approver", help="Trusted login designated by repository policy")
    args = parser.parse_args()
    response = subprocess.check_output([
        "gh", "api", "graphql", "-F", "owner={owner}", "-F", "name={repo}",
        "-F", f"number={args.issue}", "-f", f"query={QUERY}",
    ])
    print(status(json.loads(response)["data"], args.approver))


if __name__ == "__main__":
    main()
