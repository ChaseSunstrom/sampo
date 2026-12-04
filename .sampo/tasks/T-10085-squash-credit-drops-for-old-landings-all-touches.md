---
id: T-10085
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T16:09:20Z
updated: 2026-12-03T18:00:55Z
asked: derived
---
# Squash credit drops for old landings: all_touches reads only the last 50000 ledger lines…
## Raw request
> squash credit drops for old landings: all_touches reads only the last 50000 ledger lines (core.TASK_WINDOW) while map.py reads 365 days of git, so a landing whose task's touches aged out gets no task (T-6345 regression, found in review of T-6840)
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
- 2026-12-02T16:09:20Z created
- 2026-12-03T18:00:55Z dropped: duplicate of T-7686: same T-6840 follow-up, squash attribution loses tasks whose touched events age out of all_touches' TASK_WINDOW
## Follow-ups captured
