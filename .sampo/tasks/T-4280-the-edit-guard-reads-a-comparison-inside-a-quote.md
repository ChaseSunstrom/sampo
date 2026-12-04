---
id: T-4280
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:02:51Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# The edit guard reads a comparison inside a quoted awk or python program as a redirect…
## Raw request
> The edit guard reads a comparison inside a quoted awk or python program as a redirect into a file (awk '$1 > 1700', a shell-quoted y>1, a python heredoc that only reads): four refusals of read-only commands in one hour (2026-11-11), each costing a rewrite into a script file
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
- 2026-11-11T14:02:51Z created
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
