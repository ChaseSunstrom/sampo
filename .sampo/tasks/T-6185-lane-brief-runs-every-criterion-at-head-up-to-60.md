---
id: T-6185
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:58:09Z
updated: 2026-11-26T01:50:52Z
asked: derived
batched_in: T-6739
---
# lane brief runs every criterion at HEAD (up to 600 s) before its millisecond plan-gate check, so an under-planned task waits minutes to be refused
## Raw request
> lane brief runs every criterion at HEAD (up to 600 s) before its millisecond plan-gate check, so an under-planned task waits minutes to be refused
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the plan gate refuses before any criterion runs at HEAD: a stub under-planned task with a slow verify command is refused with no verify_at_head call, and a planned one still runs it and closes an already-true task — verify with `python3 plugin/tests/run.py test_lanes -k BriefGateFirst`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: BriefGateFirst red on trunk (verify_at_head called before the refusal)  <- CURRENT
2. [ ] lanes.py brief: compute plan_gaps/_door_gaps (with _autofill) before the T-6063 verify_at_head block; refuse there; NUMBERS: brief-to-refusal wall time before and after on a task with a 60 s criterion
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T04:58:09Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
