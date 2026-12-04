---
id: T-9740
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:10:45Z
updated: 2026-12-02T00:10:45Z
asked: derived
inferred_deps: [T-9685]
inferred_why: T-9685: named in its request
---
# A local builder start (lanes.py local start, ~8432) on a run_kept lane writes…
## Raw request
> A local builder start (lanes.py local start, ~8432) on a run_kept lane writes builder_proc only; with the old worker gone, the next run start stamps builder_returned while the local builder may still work. Clear run_kept at a non-pool builder start, or skip when the start's builder is alive. Found in T-9685 review (narrow pass).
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
- 2026-12-02T00:10:45Z created
## Follow-ups captured
