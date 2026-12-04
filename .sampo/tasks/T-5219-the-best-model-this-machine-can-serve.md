---
id: T-5219
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_pick.py]
depends_on: [T-5218]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:51:17Z
parent: T-4318
big_key: pick
big_sig: c417e980
harness_plan: big
batched_in: T-6786
---
# The best model this machine can serve
## Raw request
> Child pick of T-4318 (Smaller and as able): The best model this machine can serve
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo smaller pick ranks served profiles by held-out pass rate from exam gap rows among those that fit and reach the floor, names the best with its Wilson bound, says unpaired with both runs when the leader and runner-up rows come from different runs, and lists each unscored profile with the exam command that scores it — verify with `python3 plugin/tests/run.py test_smaller_pick`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on fixture serve and gap rows (a fast weak model, a strong one under the floor, an unscored one, a tie, a leader and runner-up from different runs); then smaller.pick writing research/models/serve-pick.json and the pick action  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
