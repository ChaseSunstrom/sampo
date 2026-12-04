---
id: T-4401
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T21:37:19Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# FIX: the guard calls a read-only python loop over state/ a direct state write…
## Raw request
> FIX: the guard calls a read-only python loop over state/ a direct state write (state-direct:written-from-interpreter-code, 3 in the 2026-11-11 digest): when it cannot prove a write it takes every quoted path as a write target, and its proof allows only builtin open and four imports. Read the script's AST for what it does: paths opened only for reading (open's default mode, Path.read_text, glob, os.path) with no write call anywhere are proved reads; a twin that writes stays refused. Loosens a guard: the self-change gate decides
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
- 2026-11-11T21:37:19Z created
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
