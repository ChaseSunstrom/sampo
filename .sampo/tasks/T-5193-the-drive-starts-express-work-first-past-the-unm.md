---
id: T-5193
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_express_drive.py]
depends_on: [T-5023, T-5024, T-5088]
source: user
created: 2026-11-19T06:11:41Z
updated: 2026-11-26T01:51:11Z
parent: T-4310
big_key: drive
big_sig: 14c8ed46
harness_plan: big
batched_in: T-6776
---
# The drive starts express work first, past the unmerged cap
## Raw request
> Child drive of T-4310 (The express lane): The drive starts express work first, past the unmerged cap
## Interpretation
T-4310's Design, the interfaces this child touches:
- decision: hooks.py offers a planned express task before other side work, and lanes_free counts a lane free for it past the unmerged cap exactly where lane brief takes it (T-5024); the builders cap, economy and host strain still hold
## Assumptions (confidence)
## Acceptance criteria
- [ ] with the unmerged cap reached the drive offers a planned S PERFORMANCE task ahead of an earlier ordinary one and tells it sampo lane brief, while an ordinary task still gets no lane — verify with `python3 plugin/tests/run.py test_express_drive`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] hooks.py lanes_free takes an optional candidate and skips the unmerged cap for an express one (the builders cap, economy and host strain still hold); _side_work tries express candidates first, in queue order, and judges each with its own lanes_free; the _start_how call in the drive passes the offer  <- CURRENT
2. [ ] tests in plugin/tests/test_express_drive.py, built like test_drive_side.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:41Z created
- 2026-11-19T06:19:05Z set depends_on=['T-5023', 'T-5024', 'T-5088']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
