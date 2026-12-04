---
id: T-9068
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:57:31Z
updated: 2026-12-03T17:37:36Z
asked: derived
---
# test_guard DataPythonAfter: BASH_ENV=<missing>; curl | python3 -c ... returns…
## Raw request
> FIX: test_guard DataPythonAfter: BASH_ENV=<missing>; curl | python3 -c ... returns 'pipe-shell', expected 'system' (fails on HEAD too)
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
- 2026-11-30T20:57:31Z created
- 2026-12-03T17:37:36Z dropped: stale: test_guard -k DataPythonAfter passes alone on trunk (1 test OK, 2026-12-03); also covered by dropped T-9105
## Follow-ups captured
