---
id: T-8243
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T22:17:36Z
updated: 2026-12-03T17:54:30Z
asked: derived
inferred_deps: [T-8233]
inferred_why: T-8233: named in its request
---
# Ship runs its suite niced under a load-aware slot cap, times out naming the classes that…
## Raw request
> ship runs its suite niced under a load-aware slot cap, times out naming the classes that never finished, and folds T-8208, T-8189, T-8159, T-8209 into one batch (carved out of T-8233's raw request)
> (a follow-up captured on T-8233)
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
- 2026-11-29T22:17:36Z created
- 2026-12-03T17:54:30Z dropped: done on trunk: release.py:1523 runs the ship suite niced (niced=True), :1549 names the classes still running at the deadline, :1534-1544 handles the slot-wait cut
## Follow-ups captured
