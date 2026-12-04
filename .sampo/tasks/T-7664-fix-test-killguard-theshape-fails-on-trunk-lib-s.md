---
id: T-7664
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/drill.py, plugin/lib/sampo/shadow.py]
depends_on: []
source: discovered
created: 2026-11-28T10:30:23Z
updated: 2026-12-03T17:31:14Z
asked: derived
---
# FIX: test_killguard TheShape fails on trunk: lib/sampo/drill.py:468 and…
## Raw request
> FIX: test_killguard TheShape fails on trunk: lib/sampo/drill.py:468 and lib/sampo/shadow.py:462 call os.killpg with a non-constant signal (T-5900 rule); found while checking T-7361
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
- 2026-11-28T10:30:23Z created
- 2026-11-29T23:27:40Z batched into T-8407
- 2026-12-01T07:17:59Z unbatched: dropped from T-8407
- 2026-12-03T17:31:14Z dropped: done on trunk: drill.py:469 and shadow.py:745 now call killsafe.killpg (T-5900 helper); test_killguard.py passes (19 tests) on trunk
## Follow-ups captured
