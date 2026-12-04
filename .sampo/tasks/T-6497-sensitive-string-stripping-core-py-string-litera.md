---
id: T-6497
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T18:49:35Z
updated: 2026-11-29T22:09:45Z
asked: derived
done_in: T-6841
---
# sensitive() string stripping (core.py _STRING_LITERAL) lets an apostrophe in a comment…
## Raw request
> SECURITY: sensitive() string stripping (core.py _STRING_LITERAL) lets an apostrophe in a comment blank code up to the next quote, so an exec( after it is never seen: the adversary floor fails open. Pre-existing in HEAD. Fix: strip balanced string tokens only; test with the line x = 1  # it's; exec(p); print('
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
- 2026-11-25T18:49:35Z created
- 2026-11-25T19:24:41Z repros from T-5715 review 5 (pre-existing, not changed here): (a) _REGEX_EXEC treats any / as a regex start: '+x = a / b; eval(payload); c/d.exec(1)' loses eval( so sensitive() is []; (b) _STRING_LITERAL's lookbehind skips the opening quote of f"a": '+x = f"a"; exec(payload); y = "z"' loses exec(. Fix both in one change with the other string-literal work.
- 2026-11-26T01:51:47Z batched into T-6841
- 2026-11-29T22:09:45Z done in T-6841 (batch)
## Follow-ups captured
