---
id: T-8639
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-11-30T06:40:24Z
asked: verbatim
batched_in: T-8671
---
# Lane-start deferrals are logged with the limit that binds, then the limits are tuned…
## Raw request
> FIX: Lane-start deferrals are logged with the limit that binds, then the limits are tuned from the log
>   Ready time is 36.8% of task hours: median wait before a lane exists 19.8 h, 9,187 h in total; in 213 of 226 long waits 4 or more tasks were executing.
>   Cause: serve.py:2134 and lanes.py:6069 defer a lane start without a ledger row, so which limit binds (load gate, PARALLEL_MAX = 3 at serve.py:482, leases, budget) is unknown.
>   Fix: every deferral writes lane_start_deferred with the binding limit and its value; a daily roll-up names the top limit; tune that limit with numbers before and after.
>   Overlaps: T-6410 T-6737 T-8474 T-5081 T-8396.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a deferred start writes one row naming the binding limit, and sampo lane why-waiting prints the roll-up :: python3 plugin/tests/run.py test_serve test_lanes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T06:04:50Z created
- 2026-11-30T06:40:24Z batched into T-8671
## Follow-ups captured
