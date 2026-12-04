---
id: T-5231
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_stalled_work.py]
depends_on: [T-5228, T-5015]
source: user
created: 2026-11-19T06:12:41Z
updated: 2026-11-26T01:51:18Z
parent: T-4320
big_key: stalled
big_sig: 135e10ba
harness_plan: big
batched_in: T-6788
---
# Work the steward stall watch names is told with its one action
## Raw request
> Child stalled of T-4320 (Nothing sits): Work the steward stall watch names is told with its one action
## Interpretation
T-4320's Design, the interfaces this child touches:
- none names its files: read T-4320's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a self-check stalled_work in selfcheck.CHECKS reads steward_stall.stalled and names each live session and each active task with a live builder gone quiet past its threshold, with its silence against its usual gap and one action (message or stop the agent, sampo lane recover ID, or sampo task block ID with why); a task with no live builder, a task lanes.stalled already names and a closed session are left out, the same row is told once, and with no row it says nothing — verify with `python3 plugin/tests/run.py test_stalled_work`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first in plugin/tests/test_stalled_work.py with a stubbed steward_stall.stalled and planted briefs; then the check on its own CHECKS line (as T-3540 adds its own)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:41Z created
- 2026-11-19T06:19:23Z set depends_on=['T-5228', 'T-5015']
- 2026-11-26T01:51:18Z batched into T-6788
## Follow-ups captured
