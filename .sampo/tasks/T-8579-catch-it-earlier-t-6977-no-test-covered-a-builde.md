---
id: T-8579
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T04:34:49Z
updated: 2026-12-03T17:56:52Z
asked: derived
---
# Catch it earlier (T-6977): no test covered a builder stamp that outlived its launch:…
## Raw request
> T-6977 (A brief's builder: stamp from days ago with no lane and no live agent makes brief…) wasn't caught before it shipped: no test covered a builder stamp that outlived its launch: brief_ready's skip was tested only for a fresh stamp; StaleBuilderStamp now asserts both sides and the window default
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
- 2026-11-30T04:34:49Z created
- 2026-12-03T17:56:52Z dropped: done on trunk: plugin/tests/test_lanes.py:3325 StaleBuilderStamp asserts both sides and the window default; 5 tests OK
## Follow-ups captured
