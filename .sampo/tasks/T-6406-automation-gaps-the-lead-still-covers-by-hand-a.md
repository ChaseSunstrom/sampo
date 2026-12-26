---
id: T-6406
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T13:45:03Z
updated: 2026-11-26T01:51:27Z
asked: verbatim
inferred_deps: []
batched_in: T-6805
---
# Automation gaps the lead still covers by hand: a headless run's lane that ends with work…
## Raw request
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
- 2026-11-25T13:45:03Z created
- 2026-11-25T16:22:23Z steer: 2026-11-25 16:19 UTC: 5 of 6 sampo run lanes (T-5085 T-5716 T-5093 T-5094 T-5121) hit the 60-min worker timeout, killed while in their own whole-suite sampo check (fixed by T-6441, a7556a15b), and were kept with uncommitted work; the runner then skips them (task active, lane new can't reuse). The runner itself should resume a kept lane once in the same worktree (claude -p with the lane's recovery text) before a hand recover.
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
