---
id: T-5942
type: SECURITY
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:17:11Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# Builder lanes and headless pilots can run lead-only sampo verbs (drive on, autonomy full, standing grants): the guard confines lanes only for sampo check; give one lane-callable allow-list of sampo verbs and refuse the rest from a lane
## Raw request
> Builder lanes and headless pilots can run lead-only sampo verbs (drive on, autonomy full, standing grants): the guard confines lanes only for sampo check; give one lane-callable allow-list of sampo verbs and refuse the rest from a lane
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] from a lane cwd or a headless pilot, sampo drive on, sampo autonomy full, sampo ship auto on and sampo standing are refused by the guard, while the verbs a builder needs (lane start, task evidence, task log, check, prove, outline, sym) pass; an allow-list, not a deny-list — verify with `python3 plugin/tests/run.py test_guard -k LaneVerbAllow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: enumerate the verbs builder briefs and the agent contract use, make them the lane allow-list in fmguard, refuse every other sampo verb from a lane with one line naming the list  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:17:11Z created
- 2026-11-22T19:23:44Z fold in: c.caller_is_lane() (T-5903) is the shared lane-caller check; make it fail closed on OSError and use it for every lead-only gate (lane new --why ~lanes.py 1117, --unverified, recover --release)
- 2026-11-22T19:34:16Z fold in (T-5903 re-audit, pre-existing): lanes.py:1136 'lane rm --why' gates only on p.lane, so sampo -p SLUG lane rm T --why x from a lane or the headless pilot drops its own work; use p.lane or c.caller_is_lane(). Also: a subagent builder (no HEADLESS_ENV) that cd's to the main checkout reads as a non-lane caller; check builder_confine blocks that cd.
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
