---
id: T-8251
type: SECURITY
tier: L
status: captured
priority: normal
scope: [plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-29T22:32:31Z
updated: 2026-11-29T22:32:31Z
asked: derived
---
# SECURITY: sensitive() _REGEX_EXEC (T-0118, pre-existing in HEAD) deletes any span from a…
## Raw request
> SECURITY: sensitive() _REGEX_EXEC (T-0118, pre-existing in HEAD) deletes any span from a regex-looking / to .exec( after an operator or comma, so a line like x = /b; exec(p); /d/.exec( hides exec(; it also backtracks on backslash runs. Fix: a regex literal body that can't span a ; or a value, with a test.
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
- 2026-11-29T22:32:31Z created
## Follow-ups captured
