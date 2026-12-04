---
id: T-7073
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:03:50Z
updated: 2026-12-03T17:58:24Z
asked: derived
---
# Selfcheck: test_a_stop_with_no_work_and_nothing_listed_skips_the_event_scan passes a…
## Raw request
> selfcheck: test_a_stop_with_no_work_and_nothing_listed_skips_the_event_scan passes a lambda without the builders kwarg that hooks._running now takes (red on trunk too)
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
- 2026-11-27T02:03:50Z created
- 2026-12-03T17:58:24Z dropped: stale: test_a_stop_with_no_work_and_nothing_listed_skips_the_event_scan now uses lambda *a, **k (test_selfcheck.py:316), python3 plugin/tests/run.py test_selfcheck green (41 tests OK) on trunk
## Follow-ups captured
