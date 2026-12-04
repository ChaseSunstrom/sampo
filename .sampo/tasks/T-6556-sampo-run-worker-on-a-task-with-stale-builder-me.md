---
id: T-6556
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T23:55:52Z
updated: 2026-11-26T01:50:00Z
asked: derived
group: lane close with uncommitted work
batched_in: T-6644
---
# sampo run worker on a task with stale builder meta cannot finish it: finished work stays active and unmerged
## Raw request
> sampo run worker on a task with stale builder meta cannot finish it: finished work stays active and unmerged
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a sampo run worker's task finish in its lane records and closes even when the brief carries builder meta from an earlier lane brief — verify with `python3 plugin/tests/run.py test_parallel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test, then have serve._run_pool drop or supersede the stale builder meta when it starts a worker (met on T-5084; refusal in cli.cmd_task, T-4606)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T23:55:52Z created
- 2026-11-26T01:50:00Z batched into T-6644
## Follow-ups captured
