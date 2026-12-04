---
id: T-7979
type: SECURITY
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/landlock.py]
depends_on: []
source: discovered
created: 2026-11-29T09:42:11Z
updated: 2026-11-29T23:27:58Z
asked: derived
batched_in: T-8423
---
# SECURITY: confined workers can still append forged lines to events.jsonl and spend.jsonl…
## Raw request
> SECURITY: confined workers can still append forged lines to events.jsonl and spend.jsonl (shared logs granted by state_grants); route the quiet hook's appends to the worker's own folder or sign them. T-5909 narrowed the state to these two logs; the criterion 'its own task's files' is not met for them (review intent MEDIUM)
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
- 2026-11-29T09:42:11Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
