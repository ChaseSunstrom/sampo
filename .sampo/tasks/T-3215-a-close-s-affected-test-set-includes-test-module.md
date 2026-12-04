---
id: T-3215
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T15:04:37Z
updated: 2026-11-26T01:49:47Z
batched_in: T-6628
---
# A close's affected-test set includes test modules from lanes merged and reverted inside…
## Raw request
> a close's affected-test set includes test modules from lanes merged and reverted inside the task's window (test_callcards, test_self_aware, test_smith_cards after T-3160/T-3126's reverts), so run.py fails on names that match nothing: drop modules not on disk from the affected set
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
- 2026-11-05T15:04:37Z created
- 2026-11-26T01:49:47Z batched into T-6628
## Follow-ups captured
