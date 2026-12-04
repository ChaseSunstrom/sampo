---
id: T-8633
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-11-30T06:40:23Z
asked: verbatim
batched_in: T-8670
---
# Zero-cost review pre-flight: a pilot pays for no review it could have skipped, pins the…
## Raw request
> FIX: Zero-cost review pre-flight: a pilot pays for no review it could have skipped, pins the tip through every lens batch, and always writes how the run ended and what it cost
>   Tip moved mid-review 49 runs, USD 34.16; "not awaiting a merge" decided after paying 107 runs, USD 18.98; runs with no pilot_done at all 183, USD 72.33 (one run on T-5970 cost USD 23.46); no verdict / no JSON answer 44 runs, USD 13.35. Waiting-bucket spend kept going after T-6966's fix landed (2026-11-26 22:50Z): 778 runs, USD 192.02 after vs 223 runs, USD 125.68 before.
>   Cause: lanepilot.py:413-425 checks reviewed_tip and the stamp, then is_big, and only then lanes.awaiting_merge; the tip is read once (lanepilot.py:2566 notices the move after the spend); pilot_done is written only at pilotsig.py:414, so a crash or kill leaves no outcome and no USD; "no JSON answer" (pilotsig.py:346, mapped at lanepilot.py:2820) goes to a paid repair.
>   Fix: one pre-flight before any paid child that runs every free check (waiting, awaiting, contract, settle, tip already reviewed); re-read the tip before each lens batch and stop at the first move; write a pilot_aborted row in a finally with the reason and the USD spent so far; a per-run USD cap; a no-JSON answer gets one cheap parse retry, never a full re-review.
>   Overlaps: T-6966 T-7047 T-6846 T-8617.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a pilot whose lane is not awaiting, or whose tip moves between lens batches, spends nothing more and writes pilot_aborted with its USD; a killed run still leaves an outcome row :: python3 plugin/tests/run.py test_lanepilot test_pilotsig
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
- 2026-11-30T06:40:23Z batched into T-8670
## Follow-ups captured
