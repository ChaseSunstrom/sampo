---
id: T-4085
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T15:42:23Z
updated: 2026-11-09T15:42:35Z
---
# Catch it earlier (T-4080): the scope tests used hand-made files with no history, so no…
## Raw request
> T-4080 (FIX: a close refuses a new module's owed companions (fm alias, MASTER.md, docs/map shard) as out of scope, and task set scope='a b' stores one path: T-3273, T-3275, T-3276, T-3285 left for hand closes) wasn't caught before it shipped: the scope tests used hand-made files with no history, so no test had a module whose companions shape knows; the refusal-memory test changed only the brief and the tip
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
- 2026-11-09T15:42:23Z created
- 2026-11-09T15:42:35Z dropped: duplicate: the catch-it-earlier capture of T-4080, covered by its own regression tests
## Follow-ups captured
