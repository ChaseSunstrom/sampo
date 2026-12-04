---
id: T-3798
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:39:17Z
updated: 2026-11-26T01:49:48Z
batched_in: T-6629
---
# Capability miss can't be closed when the probe itself was the point: a command that…
## Raw request
> Capability miss can't be closed when the probe itself was the point: a command that checked a sibling project's venv for a module (and ended in a failing ls) logged capability_miss 'cryptography'; the fix was a new venv for this project, but miss.py's fix_paired only counts when the module is importable in Sampo's own python3, and the exact probe can never pass, so finish refuses a done task. Check presence with the project's interpreter (or the fixing command's), and let a passing run that imports the module close it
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
- 2026-11-08T00:39:17Z created
- 2026-11-26T01:49:48Z batched into T-6629
## Follow-ups captured
