#!/usr/bin/env python3
"""Check GitHub completion evidence after merge. Never update issues or boards."""
import argparse
import json
import subprocess

QUERY = """
query($owner: String!, $name: String!, $issue: Int!, $pr: Int!) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { name }
    pullRequest(number: $pr) {
      id merged baseRefName headRefOid
      mergeCommit { oid parents(first: 1) { nodes { oid } } }
      closingIssuesReferences(first: 100) { nodes { id } }
    }
    issue(number: $issue) {
      id closed stateReason
      timelineItems(last: 1, itemTypes: [CLOSED_EVENT]) {
        nodes { ... on ClosedEvent {
          closer { __typename ... on PullRequest { id } ... on Commit { oid } }
        } }
      }
    }
  }
}
"""


def completion_gap(repo, base, head):
    pr, issue = repo["pullRequest"], repo["issue"]
    if not pr or not issue or not repo["defaultBranchRef"]:
        return "Cannot resolve PR, issue or default branch"
    if not pr["merged"] or not pr["mergeCommit"]:
        return "Merge unconfirmed"
    if pr["baseRefName"] != repo["defaultBranchRef"]["name"] or pr["headRefOid"] != head:
        return "Wrong target or unreviewed head"
    commit = pr["mergeCommit"]
    parents = commit["parents"]["nodes"]
    if not parents or parents[0]["oid"] != base:
        return "Merge parent differs from the reviewed base"
    if not issue["closed"] or issue["stateReason"] != "COMPLETED":
        return "Issue not closed as completed"

    # GitHub attributes automatic closure to the PR or to its merge commit.
    events = issue["timelineItems"]["nodes"]
    closer = events[0]["closer"] if events else None
    if closer:
        if closer.get("id") != pr["id"] and closer.get("oid") != commit["oid"]:
            return "Another change closed this issue"
    else:
        links = pr["closingIssuesReferences"] or {}
        if issue["id"] not in {node["id"] for node in links.get("nodes", [])}:
            return "Cannot verify the PR closes this issue"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issue", type=int)
    parser.add_argument("pr", type=int)
    parser.add_argument("reviewed_base")
    parser.add_argument("reviewed_head")
    args = parser.parse_args()
    response = subprocess.check_output([
        "gh", "api", "graphql", "-F", "owner={owner}", "-F", "name={repo}",
        "-F", f"issue={args.issue}", "-F", f"pr={args.pr}", "-f", f"query={QUERY}",
    ])
    repo = json.loads(response)["data"]["repository"]
    gap = completion_gap(repo, args.reviewed_base, args.reviewed_head)
    if gap:
        raise SystemExit(gap)
    print(f"Verified issue #{args.issue} and PR #{args.pr} at {repo['pullRequest']['mergeCommit']['oid']}")


if __name__ == "__main__":
    main()
