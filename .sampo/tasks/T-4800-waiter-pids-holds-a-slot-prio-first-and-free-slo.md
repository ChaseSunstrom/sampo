---
id: T-4800
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T08:39:44Z
updated: 2026-11-29T14:15:41Z
done_in: T-6690
---
# - `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2…
## Raw request
> - `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2 slot files per pass per waiting thread. Take one snapshot per pass
> (noticed by an agent; research T-4789-review)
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
- 2026-11-16T08:39:44Z created
- 2026-11-26T01:50:27Z batched into T-6690
- 2026-11-29T14:15:41Z done in T-6690 (batch)
## Follow-ups captured
