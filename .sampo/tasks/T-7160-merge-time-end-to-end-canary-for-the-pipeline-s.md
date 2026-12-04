---
id: T-7160
type: FEATURE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T05:41:32Z
updated: 2026-11-29T23:25:48Z
asked: derived
batched_in: T-8315
---
# Merge-time end-to-end canary for the pipeline's own modules (serve.py, lanes.py,…
## Raw request
> FEATURE: merge-time end-to-end canary for the pipeline's own modules (serve.py, lanes.py, lanepilot.py, train.py, board.py): before a lane changing them lands, the train runs one fixture repo through brief, stub builder, return, stub review, land and the runner's planning pass on a copy of a real repo, and refuses the merge unless the outcome counts are right (planning scopes more than 0, the lane lands, an orphan is adopted). Unit tests at fixture scale passed while the runner scoped 0 of N and 26 lanes sat orphaned for days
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
- 2026-11-27T05:41:32Z created
- 2026-11-28T21:20:55Z steer: 2026-11-28 user asked why fixes keep breaking; this whole-pipeline trial run is the answer. Next after T-7750; no new pipeline-module features land before it and T-7045/T-7046.
- 2026-11-29T23:25:48Z batched into T-8315
## Follow-ups captured
