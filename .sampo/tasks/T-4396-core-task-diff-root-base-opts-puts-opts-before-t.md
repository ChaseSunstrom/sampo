---
id: T-4396
type: CLEAN
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T21:34:15Z
updated: 2026-11-11T21:34:15Z
---
# core.task_diff(root, base, *opts) puts opts before the revisions, so a path limit passed…
## Raw request
> core.task_diff(root, base, *opts) puts opts before the revisions, so a path limit passed as an opt diffs the working tree against the index: give it a paths= argument (noticed by T-4381's builder, who wrote the wrong call first)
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
- 2026-11-11T21:34:15Z created
## Follow-ups captured
