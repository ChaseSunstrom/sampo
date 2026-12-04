---
id: T-9930
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T06:08:21Z
updated: 2026-12-03T17:59:38Z
asked: derived
inferred_deps: [T-7014]
inferred_why: T-7014: named in its request
---
# A review pilot's fix round on lane T-X is denied a lease that task T-X itself holds…
## Raw request
> a review pilot's fix round on lane T-X is denied a lease that task T-X itself holds under the lead's session (T-7014's pilot was denied pilotsig.py::tick, T-6524's denied train.py::_close, 2026-11-27): a lease taken for a task must not block that task's own pilot or fixer, and a builder's leases should end when it returns
> (a follow-up captured on T-4840)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T06:08:21Z created
- 2026-12-03T17:59:38Z dropped: done on trunk: same text as T-7038 (done in T-8304); trunk has 9d47ac230f Merge T-6238 (pilot fix session for task X not refused symbols X leases) and 52242ae341 (every return path drops builder leases)
## Follow-ups captured
