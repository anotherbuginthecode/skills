# Dependent pull requests

- Map dependencies before coding. Reject cycles. Prefer waiting for merged prerequisites when stacking adds no value.
- Stack only on open prerequisites with independent Approve and no blocker. With multiple unmerged prerequisites, build the combined base in dependency order and verify the combined behavior.
- Target the actual prerequisite branch. Review only the child diff against that base. Track every parent revision.
- When a parent changes, update affected descendants. When it merges, retarget to the remaining prerequisite or the default branch. Refresh branches and repeat tests, review and CI against the new base.
- Merge only with authority, in dependency order. A parent merge never authorizes a child merge.
