---
id: T-7982
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T09:55:31Z
updated: 2026-11-29T23:25:47Z
asked: derived
batched_in: T-8314
---
# Python3 -c CODE -m ruff skips the installer check: _installer_argv finds no installer…
## Raw request
> SECURITY: python3 -c CODE -m ruff skips the installer check: _installer_argv finds no installer script, and the -m after the -c code is read as the checker module (fmguard.py ~12590). Found in review of T-7914; pre-existing.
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
- 2026-11-29T09:55:31Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
