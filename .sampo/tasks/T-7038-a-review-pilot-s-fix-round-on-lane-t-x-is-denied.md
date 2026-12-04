---
id: T-7038
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T00:53:29Z
updated: 2026-12-02T14:51:49Z
asked: derived
inferred_deps: [T-6524, T-7014]
inferred_why: T-6524: named in its request; T-7014: named in its request
done_in: T-8304
---
# A review pilot's fix round on lane T-X is denied a lease that task T-X itself holds…
## Raw request
> a review pilot's fix round on lane T-X is denied a lease that task T-X itself holds under the lead's session (T-7014's pilot was denied pilotsig.py::tick, T-6524's denied train.py::_close, 2026-11-27): a lease taken for a task must not block that task's own pilot or fixer, and a builder's leases should end when it returns
> (a follow-up captured on T-7014)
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
- 2026-11-27T00:53:29Z created
- 2026-11-29T23:25:35Z batched into T-8304
- 2026-12-02T14:51:49Z done in T-8304 (batch)
## Follow-ups captured
