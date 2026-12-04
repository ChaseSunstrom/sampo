---
id: T-5314
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_pause_until.py]
depends_on: [T-5290]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:19Z
parent: T-4335
big_key: c2
big_sig: 085790f4
harness_plan: big
batched_in: T-6791
---
# Every pause owned with its lift: sampo pause on --until, and an agent pause lifts itself
## Raw request
> Child c2 of T-4335 (Operations): Every pause owned with its lift: sampo pause on --until, and an agent pause lifts itself
## Interpretation
T-4335's Design, the interfaces this child touches:
- none names its files: read T-4335's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] with FOREMAN_NOW pinned, a pause with --until lifts at that time whoever set it, an agent pause without --until lifts after sixty minutes, the user pause without a time stays on, an agent never shortens a user pause, each lift is logged as pause_off by expiry, and the bare sampo pause names owner and lift — verify with `python3 plugin/tests/run.py test_pause_until`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with FOREMAN_NOW pinned over a fixture state folder; adopt T-4165 into this child  <- CURRENT
2. [ ] the owner record gains until; set_panic(until=) keeps the never-looser rule; pause_info returns until; panicked() reads an expired pause as lifted and removes the flag once
3. [ ] sampo pause on --until TIME (HH:MM local, +NNm or ISO); pause_line names the lift time; the bare sampo pause names owner and lift for the machine pause and each project own
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-19T06:20:09Z set depends_on=['T-5290']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
