---
id: T-6212
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:20Z
updated: 2026-11-26T01:50:54Z
asked: derived
inferred_deps: [T-5715]
inferred_why: T-5715: named in its request
batched_in: T-6743
---
# The land never closes a lane whose tip is already on trunk (merged by a stacked lane):…
## Raw request
> The land never closes a lane whose tip is already on trunk (merged by a stacked lane): T-5715's tip da1d67e40 is on foreman/build, the task stays active, and --first says 'still building' (train._first_state); a lane whose tip is an ancestor of main should be closed by the land's close path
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
- 2026-11-23T06:06:20Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
