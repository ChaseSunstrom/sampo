---
id: T-7384
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-27T14:57:08Z
updated: 2026-12-02T13:45:53Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_lanepilot_fix.py -q, python3 -m pytest plugin/tests/test_lanepilot.py -q]
done_in: T-8412
---
# A refused lane accept becomes a fix-round finding: the pilot reads the refusal line and hands it to the builder's next round instead of parking the lane
## Raw request
> A refused lane accept becomes a fix-round finding: the pilot reads the refusal line and hands it to the builder's next round instead of parking the lane
## Interpretation
Reading 1: a pilot whose accept is refused (speed gate, scope, or audit) turns the refusal line into a finding and starts the builder's next fix round with it. Reading 2: the pilot only records the refusal and parks the lane for a human. Reading 1 holds: the task title says the pilot hands the refusal to the next round instead of parking the lane, so parking is the behaviour being removed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a pilot whose accept is refused (speed gate, scope, audit) starts a fix round with the refusal as its finding — verify with `python3 plugin/tests/run.py test_lanepilot -k RefusedAccept`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the finding record the pilot already writes for audit failures, with the refusal line as its text; fails if: refusal lines lack a structured reason, so the finding has no usable text. 2. do less: attach the refusal text to the parked lane and keep parking; likely outcome: the builder never sees the refusal and the lane stays parked. 3. add a new finding kind for refusals; fails if: the fix-round consumer ignores unknown finding kinds, so the finding is dropped. Choice 1 (65%): reusing the existing finding record needs no new kind, and the consumer already handles it, so only the routing has to change.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test: refused accept yields a finding  <- CURRENT
2. [ ] route the refusal into the fix round
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T14:57:08Z created
- 2026-11-27T15:26:16Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T15:26:24Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot.py
- 2026-11-28T03:47:53Z set priority=urgent
- 2026-11-29T23:27:46Z batched into T-8412
- 2026-11-30T06:05:24Z data: passed but not landed: USD 42.40 over 97 review runs (mine 2026-11-30)
- 2026-12-02T13:45:53Z done in T-8412 (batch)
## Follow-ups captured
