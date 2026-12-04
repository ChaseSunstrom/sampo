---
id: T-8637
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-11-30T06:40:26Z
asked: verbatim
batched_in: T-8672
---
# Lane lifecycle times environment test matrix: remade, stacked, parked, beside a ship,…
## Raw request
> FIX: Lane lifecycle times environment test matrix: remade, stacked, parked, beside a ship, restart with queued closes, on tmpfs and ext4, with odd PATH shapes
>   Escapes a later task found: lane lifecycle paths 6 (remade, stacked, parked, beside a ship), restart/execv with queued closes 4, tmpfs vs ext4 and PATH-shape differences; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: lane tests build one fresh lane on one filesystem; lanes.py:10527 _reexec_if_code_changed has no test with closes queued.
>   Fix: one parametrised fixture that drives a lane through each lifecycle state, crossed with a tmpfs and an ext4 scratch dir and a minimal PATH; a test that re-execs with closes queued and checks none is lost.
>   Overlaps: T-6710 T-5796.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: the matrix runs every lifecycle state on both filesystems and the re-exec with queued closes keeps them all :: python3 plugin/tests/run.py test_lanes test_train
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
- 2026-11-30T06:40:26Z batched into T-8672
## Follow-ups captured
