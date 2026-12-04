---
id: T-9601
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T17:12:28Z
updated: 2026-12-01T17:21:06Z
asked: derived
---
# test_friction.FailureClasses.test_the_land_end_starts_a_detached_scan_and_never_waits_on_…
## Raw request
> FIX: test_friction.FailureClasses.test_the_land_end_starts_a_detached_scan_and_never_waits_on_it fails on base f2316e74: train._scan_failures passes the child to c.reap_later, whose thread calls child.wait(), and the test asserts wait is never called; fix the test (wait in a reaper thread is no land wait) or the reaper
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
- 2026-12-01T17:12:28Z created
- 2026-12-01T17:21:06Z fixed in T-4978's lane (8d5b68ad0a): the test now asserts only the land thread never waits; core.reap_later's daemon thread waits by design (T-8705). Drop when T-4978 lands.
## Follow-ups captured
