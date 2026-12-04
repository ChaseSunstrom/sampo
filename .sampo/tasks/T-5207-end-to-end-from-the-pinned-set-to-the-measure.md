---
id: T-5207
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_yardstick_whole.py]
depends_on: [T-5204, T-5206, T-5005, T-5009]
source: user
created: 2026-11-19T06:11:58Z
updated: 2026-11-26T01:51:09Z
parent: T-4314
big_key: c5
big_sig: 53fc5cbc
harness_plan: big
batched_in: T-6771
---
# End to end from the pinned set to the measure
## Raw request
> Child c5 of T-4314 (The yardstick): End to end from the pinned set to the measure
## Interpretation
T-4314's Design, the interfaces this child touches:
- none names its files: read T-4314's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] from fixture rows for both arms on three suites, pin, a run on each arm with fake runners, the recorded row and sampo measure give yardstick-suites 3 and a yardstick-gap equal to the paired fixture gap — verify with `python3 plugin/tests/run.py test_yardstick_whole`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_yardstick_whole on a temp state dir: pin, run local and claude through the bench verb with fake runners, then sampo measure on the recorded row  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:58Z created
- 2026-11-19T06:19:15Z set depends_on=['T-5204', 'T-5206', 'T-5005', 'T-5009']
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
