---
id: T-5202
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_reach.py]
depends_on: [T-5198, T-5201, T-5005]
source: user
created: 2026-11-19T06:11:47Z
updated: 2026-11-26T01:51:16Z
parent: T-4311
big_key: c5
big_sig: dced4a72
harness_plan: big
batched_in: T-6784
---
# Two measures hold the minute
## Raw request
> Child c5 of T-4311 (Other machines within a minute): Two measures hold the minute
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: existing, in flight: T-5005 sampo measure in plugin/lib/sampo/measure.py with its MEASURES registry (one function and one line per measure; the read filters event names); T-5004 records merged_at, the moment of the fast-forward, in the result of train._run; T-5007 rewrites the fast-forward block of train._run (a train onto an integration branch moves it by update-ref and logs no landing) and the land loop where announce_skills is called
- note: external deps for expand: c2 waits on T-5004 and T-5007 (both edit the fast-forward block of train._run that c2 calls from); c5 waits on T-5005 (measure.py); c6 waits on T-3881 (update.py and its parser)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure merge-to-sessions and merge-to-boxes print the windowed medians from seeded reach_sessions and box_live events, exit 1 over --max 1, count a refused or unreachable box as a miss, and exit 1 on an empty window under a bound — verify with `python3 plugin/tests/run.py test_measure_reach`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over a seeded ledger  <- CURRENT
2. [ ] two functions and two MEASURES lines, and the event filter of measure.read widened to the two new events
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:47Z created
- 2026-11-19T06:19:08Z set depends_on=['T-5198', 'T-5201', 'T-5005']
- 2026-11-26T01:51:16Z batched into T-6784
## Follow-ups captured
