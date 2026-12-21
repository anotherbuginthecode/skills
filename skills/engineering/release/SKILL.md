---
name: release
description: "Assess a release candidate, prepare version and notes, or explicitly publish a verified version. Default to read-only readiness checks."
disable-model-invocation: true
user-invocable: true
argument-hint: "[version] [--dry-run | --publish]"
---

# Release

Default to dry-run. Reject conflicting modes. Merge authority never authorizes publishing or deployment. Use the repository’s release policy and tools.

## Check the candidate

1. Identify the target repository, channel, last applicable release and exact candidate commit. Confirm ancestry and review the actual range, including reverts. For a first release state the baseline. Resolve the proposed version from project conventions and compatibility impact.
2. Check CI, approvals, current acceptance evidence and integrated behavior on that candidate. Verify artifact provenance, configuration and dependency compatibility. Review breaking changes, data migrations, mixed versions and recovery. Flag irreversible steps and missing safeguards.
3. Draft user-facing release notes grouped by outcome. Include migration actions, known limitations, rollout checks, rollback triggers and the last usable version. For operational planning or post-release assessment read [rollout](references/rollout.md).

Report version, revision, included changes, proof, risks and one readiness verdict.

- `NOT_READY` for a known failed requirement, incompatible version or unsafe rollout.
- `BLOCKED` for missing evidence, ambiguous policy or unresolved scope.
- `READY` only when every required check passes.

## Publish only on explicit request

Dry-run ends with the report. Never create files, tags, drafts or remote changes in this mode. Publication requires `--publish`, an explicit version, READY and separate authority for the target. Recheck candidate SHA, checks, tag and destination immediately before acting. Stop on drift or if publishing also deploys without deployment approval.

Use the documented process once. Never move a tag or overwrite a release. On retry inspect existing state first. Verify the published version, commit and artifacts, then report the URL or partial state. Never claim deployment or product success from publication alone.
