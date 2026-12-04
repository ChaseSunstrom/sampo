---
id: T-9246
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:51:19Z
updated: 2026-12-03T07:55:31Z
asked: derived
---
# killsafe.kill and settings.py:408 can reach os.kill with pid 0/1/-1 from a Mock in…
## Raw request
> FIX: killsafe.kill and settings.py:408 can reach os.kill with pid 0/1/-1 from a Mock in test_code_tui: refuse pid <= 1 in killsafe.kill and assert real int pids in tests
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
- 2026-12-01T04:51:19Z created
- 2026-12-03T07:55:31Z dropped: done on trunk: killsafe.safe() requires an int pid > 1 and killsafe.kill refuses otherwise (plugin/lib/sampo/killsafe.py:27-29,108-114, T-6095; tests/test_killsafe.py 16 passed); settings.py has no os.kill now
## Follow-ups captured
