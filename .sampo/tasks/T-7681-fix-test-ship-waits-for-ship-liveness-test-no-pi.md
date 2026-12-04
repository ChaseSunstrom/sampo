---
id: T-7681
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T11:39:17Z
updated: 2026-11-29T08:06:38Z
asked: derived
inferred_deps: [T-7665]
inferred_why: T-7665: named in its request
---
# FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check is red on trunk: serve.py…
## Raw request
> FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check is red on trunk: serve.py _Adopted.wait uses os.kill(pid, 0) (T-7360) outside PID_ONLY; use core.same_process with the start ticks. T-7665 holds the serve.py lease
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
- 2026-11-28T11:39:17Z created
- 2026-11-29T08:06:34Z folded into T-7922 (one urgent planned FIX for all 5 trunk-red classes)
- 2026-11-29T08:06:38Z dropped: duplicate: folded into T-7922
## Follow-ups captured
