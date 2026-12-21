#!/usr/bin/env python3
"""Preview or persist a bounded set of priority choices for the current repo."""
import argparse
import json
import subprocess

LEVELS = ("P0", "P1", "P2")
QUERY = """
query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    issue(number: $number) {
      closed
      labels(first: 100) { nodes { name } pageInfo { hasNextPage } }
      projectItems(first: 100, includeArchived: false) {
        nodes {
          id
          status: fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
          current: fieldValueByName(name: "Priority") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
          project {
            id number url closed
            owner { ... on User { login } ... on Organization { login } }
            priority: field(name: "Priority") {
              __typename
              ... on ProjectV2SingleSelectField { id options { id name } }
            }
          }
        }
      }
    }
  }
}
"""


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def read_item(url, number):
    response = gh("api", "graphql", "-F", "owner={owner}", "-F", "repo={repo}",
                  "-F", f"number={number}", "-f", f"query={QUERY}")
    issue = json.loads(response)["data"]["repository"]["issue"]
    if not issue or issue["closed"]:
        raise ValueError(f"Expected open issue #{number}")
    labels = issue["labels"]
    if labels["pageInfo"]["hasNextPage"] or any(x["name"] == "needs-human" for x in labels["nodes"]):
        raise ValueError(f"Unverified labels or human hold on #{number}")
    items = [i for i in issue["projectItems"]["nodes"] if i and i["project"]["url"] == url]
    if len(items) != 1 or (items[0]["status"] or {}).get("name") != "Todo":
        raise ValueError(f"Expected one Todo item for #{number} in {url}")
    item = items[0]
    project = item["project"]
    if project["closed"]:
        raise ValueError("Project is closed")
    field = project["priority"]
    if field is not None and sorted(o["name"] for o in field.get("options", [])) != list(LEVELS):
        raise ValueError("Priority must be a P0/P1/P2 single-select field")
    return item


def update(url, choices, apply=False):
    desired = {}
    for pair in choices:
        number, level = pair.split(":")
        if not number.isdecimal() or int(number) < 1 or int(number) in desired or level not in LEVELS:
            raise ValueError(f"Invalid or duplicate choice: {pair}")
        desired[int(number)] = level

    # Validate the whole batch before the first write.
    items = {n: read_item(url, n) for n in desired}
    project = next(iter(items.values()))["project"]
    if not project["priority"]:
        print("Create Priority (P0, P1, P2)", flush=True)
        if apply:
            gh("project", "field-create", str(project["number"]), "--owner", project["owner"]["login"],
               "--name", "Priority", "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(LEVELS))
    for n, item in items.items():
        old = (item["current"] or {}).get("name")
        if old == desired[n]:
            print(f"#{n} unchanged ({old})", flush=True)
            continue
        print(f"#{n} {old or 'unranked'} -> {desired[n]}", flush=True)
        if not apply:
            continue
        fresh = read_item(url, n)
        field = fresh["project"]["priority"]
        if not field or fresh["id"] != item["id"] or fresh["current"] != item["current"]:
            raise ValueError(f"Board changed before updating #{n}")
        options = {o["name"]: o["id"] for o in field["options"]}
        gh("project", "item-edit", "--project-id", project["id"], "--id", item["id"],
           "--field-id", field["id"], "--single-select-option-id", options[desired[n]])
        if (read_item(url, n)["current"] or {}).get("name") != desired[n]:
            raise ValueError(f"Could not verify #{n}")
        print(f"#{n} saved", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_url")
    parser.add_argument("choices", nargs="+", metavar="N:P0|P1|P2")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        update(args.project_url, args.choices, args.apply)
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Stopped. Recheck the board before retrying. {error}")
