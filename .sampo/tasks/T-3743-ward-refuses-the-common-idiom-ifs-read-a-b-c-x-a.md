---
id: T-3743
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T22:25:42Z
updated: 2026-12-03T17:41:07Z
---
# Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line…
## Raw request
> FIX: Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line that splits words on it' (a yeerr session, 2026-11-07 22:25, inside a for loop): an IFS= prefix on read (or any non-special builtin or program) lasts only for that command and never changes how the rest of the line splits; refuse only a bare IFS= assignment, an export, or a prefix on a special builtin (eval, export, readonly, set, …) followed by unquoted expansions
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
- 2026-11-07T22:25:42Z created
- 2026-11-26T01:50:24Z batched into T-6683
- 2026-12-03T07:40:56Z unbatched: T-6683 was dropped
- 2026-12-03T17:41:07Z dropped: done on trunk: fmguard.py:2680 _IFS_FOR_READ scopes an IFS= prefix to read; test_guard_pipes.py:58 and :87 (for a in ..; do IFS=: read n port <<< "$a") allowed; live probe of IFS=: read a b c <<< "$x" in and out of a for loop is not blocked
## Follow-ups captured
