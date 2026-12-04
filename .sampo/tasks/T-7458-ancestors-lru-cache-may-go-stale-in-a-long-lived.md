---
id: T-7458
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T20:09:52Z
updated: 2026-12-03T17:54:11Z
asked: derived
---
# - `_ancestors` lru_cache may go stale in a long-lived fmmcp process after reparenting…
## Raw request
> - `_ancestors` lru_cache may go stale in a long-lived fmmcp process after reparenting (LOW lead, no reproducer)
> (noticed by an agent; research T-6925-review)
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
- 2026-11-27T20:09:52Z created
- 2026-12-03T17:54:11Z dropped: stale: no _ancestors lru_cache exists on foreman/build (git grep finds only core.proc_ancestors, uncached) and no fmmcp process code
## Follow-ups captured
