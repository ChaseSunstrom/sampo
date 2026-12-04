---
id: T-7208
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:58:40Z
updated: 2026-12-03T17:58:28Z
asked: derived
---
# AlreadyTrue tests in test_lane_brief fail at HEAD: T-6361 (607353b8a) briefs any verify…
## Raw request
> AlreadyTrue tests in test_lane_brief fail at HEAD: T-6361 (607353b8a) briefs any verify naming no test file as red, and the real() verifies name none, so the tests expecting an already-true close fail. Update the tests to name a test file, or the rule's pin.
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
- 2026-11-27T06:58:40Z created
- 2026-12-03T17:58:28Z dropped: stale: test_lane_brief AlreadyTrue (test_lane_brief.py:66) green on trunk, python3 plugin/tests/run.py test_lane_brief 76 tests OK
## Follow-ups captured
