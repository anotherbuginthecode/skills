---
name: architecture
description: "Create or refresh root ARCHITECTURE.md from verified implementation. Use design for proposed behavior."
user-invocable: true
argument-hint: "[repository or existing ARCHITECTURE.md]"
---

# Architecture

Help a new teammate understand how the current system works and which rules a change must preserve.

## Verify the system

Read repository instructions and the existing document. Treat prose as a lead. Inspect manifests, entry points, configuration, schemas, migrations, deployment and tests relevant to the request. Follow a few critical flows through working code. Verify each claim against its source.

For updates, trace the effects of changed ownership, dependencies, protocols, stored data, trust boundaries, deployment or limits. Preserve verified material and stable links. Link relevant accepted ADRs. If code and a decision diverge, describe actual behavior and flag the discrepancy for reconciliation. Edit only affected sections and remove stale claims. Leave implementation, proposals and planning alone.

## Write ARCHITECTURE.md at the root

- Open with the system boundary, source of truth, dependency direction and the most important rule a contributor must preserve. Add a small diagram only if it clarifies topology or a flow.
- Organize around real concepts and flows. Give each important component a clear responsibility, inputs, outputs, dependencies, permissions and ownership limits.
- Trace critical paths in execution order. Include relevant validation, identity, authorization, state changes, side effects, response timing, cleanup and recovery. State hard limits and failure behavior at the affected step. Verify whether security-sensitive failures fail closed.
- For each invariant, link its enforcing code, schema, runtime guard or test. End with a compact source map and verification notes. Name significant evidence gaps and how to resolve them.
- Use concrete project names and define unfamiliar terms. Link detailed references. Omit empty sections, file tours, speculative limitations and repeated explanations.

Before returning, check that a reader can trace a change across boundaries, identify what could break and locate supporting evidence. Correct unsupported claims or mark them unverified. Report the path, main sources and remaining gaps.
