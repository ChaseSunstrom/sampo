---
id: T-9354
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:17:23Z
updated: 2026-12-03T17:59:56Z
asked: derived
---
# drill.py:468 and shadow.py:462 call os.killpg with SIGKILL outside sampo.killsafe;…
## Raw request
> drill.py:468 and shadow.py:462 call os.killpg with SIGKILL outside sampo.killsafe; test_killguard.TheShape fails on trunk for them (from T-5900's audit)
> (a follow-up captured on T-7362)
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
- 2026-12-01T09:17:23Z created
- 2026-12-03T17:59:56Z dropped: done on trunk: drill.py:469 and shadow.py:745 now call killsafe.killpg (T-5900); python3 -m unittest tests.test_killguard green (19 tests OK)
## Follow-ups captured
