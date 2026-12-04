---
id: T-8249
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T22:28:24Z
updated: 2026-11-29T23:28:29Z
asked: derived
batched_in: T-8450
---
# lanes.recover (lanes.py ~2853) calls remove() on any open task stamped 'merged' with a…
## Raw request
> lanes.recover (lanes.py ~2853) calls remove() on any open task stamped 'merged' with a lane folder, so a reopened task with new off-trunk work loses its lane; same stale-stamp class as T-8015 (sibling reads: lanes.py:5898, 1574, triggers.py:549, 967, hooks.py:2516, 9800, watch.py:619, live.py:206). Judge landed by lanes.landed, not the stamp. Reproduce first (T-8015 review, pre-existing)
> (a follow-up captured on T-5782)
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
- 2026-11-29T22:28:24Z created
- 2026-11-29T23:28:29Z batched into T-8450
## Follow-ups captured
