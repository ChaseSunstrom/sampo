---
id: T-9847
type: FIX
tier: M
status: dropped
priority: normal
scope: [plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: discovered
created: 2026-12-02T02:16:15Z
updated: 2026-12-03T17:46:57Z
asked: derived
inferred_deps: [T-8288]
inferred_why: T-8288: named in its request
---
# FIX: test_lanepilot_trigger has 9 failures on clean HEAD (report exception / settle /…
## Raw request
> FIX: test_lanepilot_trigger has 9 failures on clean HEAD (report exception / settle / hung verb / second run / verb not there / queued after rounds / pilot as module / last json line); the same set fails with T-8288's changes reverted, so it predates T-8288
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
- 2026-12-02T02:16:15Z created
- 2026-12-03T17:46:57Z dropped: stale: plugin/tests/test_lanepilot_trigger.py passes on trunk now (133 passed, 14 subtests)
## Follow-ups captured
- [captured T-10478] FIX: plugin/tests/test_lanepilot_trigger.py has 9 failing tests (8 FAIL, 1 ERROR) on base 4ced5e57a0, unrelated to the sentinel change: e.g. a missing verb expected 'absent' gets 'unreadable', and a non-zero-exit report has no pilot_done event (f-7bbc099c discovered)
