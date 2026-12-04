---
id: T-10329
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:16:39Z
updated: 2026-12-03T08:16:39Z
asked: derived
---
# FIX: _in_tool_folder exempts tool folders at any depth (plugin/venv/core.py in a lane…
## Raw request
> FIX: _in_tool_folder exempts tool folders at any depth (plugin/venv/core.py in a lane skips the brief; bare 'venv' is in _TOOL_FOLDERS), and lane-root detection is by folder name (~/work.lanes/app counts as a lane); pre-existing name-based design, tighten with realpath and a first-component rule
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
- 2026-12-03T08:16:39Z created
## Follow-ups captured
