---
id: T-8261
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:17:57Z
updated: 2026-11-29T23:26:58Z
asked: derived
batched_in: T-8373
---
# FIX: lane start catches every error from release_own, not only lock and OSError (lanes.py:1084)
## Raw request
> FIX: lane start catches every error from release_own, not only lock and OSError (lanes.py:1084)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] lane start still takes its scope when release_own raises a non-lock error — verify with `python3 plugin/tests/run.py test_leases`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] wrap the release_own call in lanes.py _start so any Exception is a note, not a failed start  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:17:57Z created
- 2026-11-29T23:26:58Z batched into T-8373
## Follow-ups captured
