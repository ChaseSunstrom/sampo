---
id: T-5373
type: RESEARCH
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T14:31:17Z
updated: 2026-12-03T17:28:02Z
---
# RESEARCH: consent planted by other routes than the env override (T-5372's rival read): a…
## Raw request
> RESEARCH: consent planted by other routes than the env override (T-5372's rival read): a symlinked or writable state parent, and task or meta files kept in the repo under sampo sync on, where a repo under work could ship a brief with approved=true or allow lines; list which consent fields a synced or repo-held file can set and whether any is honoured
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
- 2026-11-19T14:31:17Z created
- 2026-12-03T17:28:02Z dropped: done on trunk: sync.py:30 LOCAL_ONLY=(allow, approved, plugin_pin) stripped on import and export (sync.py:261,322,508), symlinks never followed (sync.py:221,342); test_sync.py:68 test_another_machine_imports_it_without_grants; env/symlinked state override fails closed (T-5378, T-5379)
## Follow-ups captured
