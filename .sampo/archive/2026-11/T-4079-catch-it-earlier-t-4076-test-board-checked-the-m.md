---
id: T-4079
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T15:05:30Z
updated: 2026-11-09T15:06:03Z
---
# Catch it earlier (T-4076): test_board checked the model's bounds and that every painter…
## Raw request
> T-4076 (FIX: Board QA round 1 (T-3659 step 7, 2026-11-09 shots at 1600/900/390 light and dark): the lanes panel says 75 lanes but draws 16 with no word of the rest, and the library's kept-per-hour chart is a blank box labelled 'peak 1' when nothing was kept in 24 h) wasn't caught before it shipped: test_board checked the model's bounds and that every painter draws without a fault, never what a panel says; its canvas recorded no text until this task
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
- 2026-11-09T15:05:30Z created
- 2026-11-09T15:06:03Z dropped: duplicate: T-4076's close names the gap and its canvas now records the text panels draw
## Follow-ups captured
