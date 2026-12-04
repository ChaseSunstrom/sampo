---
id: T-6352
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:15:10Z
updated: 2026-11-26T01:49:39Z
asked: derived
inferred_deps: [T-5960]
inferred_why: T-5960: named in its request
batched_in: T-6618
---
# Test fixtures that record a clean or affected run stamped with the current second and then commit race the accept's freshness rule (run time >= commit time): a second boundary between them makes the run stale and the test fails under load (T-5960's clean-accept flake); sweep test_lane_land and the other record-then-commit fixtures to record after the commit
## Raw request
> Test fixtures that record a clean or affected run stamped with the current second and then commit race the accept's freshness rule (run time >= commit time): a second boundary between them makes the run stale and the test fails under load (T-5960's clean-accept flake); sweep test_lane_land and the other record-then-commit fixtures to record after the commit
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] no fixture records a run before the commit it must cover — verify with `python3 plugin/tests/run.py test_suite_hygiene -k RecordAfterCommit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: a hygiene scan for record-then-commit fixtures, red on trunk  <- CURRENT
2. [ ] move each record after its commit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:15:10Z created
- 2026-11-26T01:49:39Z batched into T-6618
## Follow-ups captured
