---
id: T-5003
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5002, T-3731]
source: user
created: 2026-11-18T20:14:58Z
updated: 2026-11-26T01:50:13Z
inferred_deps: [T-3740]
inferred_why: T-3740: named in its request
batched_in: T-6665
---
# Board edit mode: add a custom panel with a kind picker and sample preview (slice of T-3740)
## Raw request
> Board edit mode: add a custom panel with a kind picker and sample preview (slice of T-3740)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] board.js mounts custom panels and edit mode adds one with a kind picker and sample-data preview — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test in plugin/tests/test_board.py  <- CURRENT
2. [ ] board.js custom panels and edit mode
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T20:14:58Z created
- 2026-11-18T20:15:14Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_board`
- 2026-11-18T20:15:18Z set depends_on=['T-5002', 'T-3731']
- 2026-11-26T01:50:13Z batched into T-6665
## Follow-ups captured
