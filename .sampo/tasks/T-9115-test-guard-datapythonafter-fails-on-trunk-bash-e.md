---
id: T-9115
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:32:37Z
updated: 2026-12-03T17:37:39Z
asked: derived
inferred_deps: [T-8600]
inferred_why: T-8600: named in its request
---
# test_guard DataPythonAfter fails on trunk: BASH_ENV=…; curl | python3 -c blocks as…
## Raw request
> FIX: test_guard DataPythonAfter fails on trunk: BASH_ENV=…; curl | python3 -c blocks as pipe-shell, test expects system (seen in T-8600 lane, red on HEAD 6a424a4d79)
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
- 2026-11-30T22:32:37Z created
- 2026-12-03T17:37:39Z dropped: stale: test_guard -k DataPythonAfter passes alone on trunk (1 test OK, 2026-12-03)
## Follow-ups captured
