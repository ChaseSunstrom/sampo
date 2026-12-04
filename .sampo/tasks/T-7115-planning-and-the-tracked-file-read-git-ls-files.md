---
id: T-7115
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T03:57:53Z
updated: 2026-12-03T17:58:31Z
asked: derived
---
# Planning and the tracked-file read: git ls-files runs without -z, so non-ASCII paths…
## Raw request
> Planning and the tracked-file read: git ls-files runs without -z, so non-ASCII paths come back quoted and never match a scope (pre-existing in plan_head); plan_verify is stored but nothing reads it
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
- 2026-11-27T03:57:53Z created
- 2026-12-03T17:58:31Z dropped: done on trunk: serve.py:1546 lists tracked files with ls-files -z; plan_verify is read at serve.py:3255 (T-6880) and cli.py:5375
## Follow-ups captured
