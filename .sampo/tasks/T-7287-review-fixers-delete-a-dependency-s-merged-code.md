---
id: T-7287
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:10:54Z
updated: 2026-11-29T23:26:29Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8350
---
# Review fixers delete a dependency's merged code as unasked: when a lane's review diff…
## Raw request
> Review fixers delete a dependency's merged code as unasked: when a lane's review diff includes another task's merged commits (the merged-files filter did not run), the intent lens reports that task's feature as 'done but not asked for' and the fixer removes it (T-7061's fixer removed T-7051's sampo run --service). The fixer brief should refuse to delete code whose blame is another closed task, and the review diff should drop dependency commits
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
- 2026-11-27T10:10:54Z created
- 2026-11-29T23:26:29Z batched into T-8350
## Follow-ups captured
