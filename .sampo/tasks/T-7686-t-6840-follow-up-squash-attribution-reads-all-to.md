---
id: T-7686
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-28T11:59:16Z
updated: 2026-11-29T23:28:12Z
asked: derived
inferred_deps: [T-6840]
inferred_why: T-6840: named in its request
batched_in: T-8436
---
# T-6840 follow-up: squash attribution reads all_touches' last TASK_WINDOW ledger lines,…
## Raw request
> T-6840 follow-up: squash attribution reads all_touches' last TASK_WINDOW ledger lines, so a landing whose task's touched events are older than the window gets no task name (counted, unattributed). Read touched events for squash landings with ledger_events(kinds=('touched',)), or raise the window for this check; weigh the full-archive scan's cost first.
> (a follow-up captured on T-6840)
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
- 2026-11-28T11:59:16Z created
- 2026-11-29T23:28:12Z batched into T-8436
## Follow-ups captured
