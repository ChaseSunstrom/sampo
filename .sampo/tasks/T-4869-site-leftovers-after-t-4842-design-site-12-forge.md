---
id: T-4869
type: CLEAN
tier: S
status: dropped
priority: normal
scope: [site/index.html]
depends_on: []
source: discovered
created: 2026-11-17T05:00:16Z
updated: 2026-12-03T17:28:25Z
---
# Site leftovers after T-4842: design/site/12-forge-illustrated/_src/stations.py still…
## Raw request
> Site leftovers after T-4842: design/site/12-forge-illustrated/_src/stations.py still bakes stale numbers and would overwrite the template placeholders if re-run; rune.py step() strings still teach 'fm genesis' (only the export maps them); site/index.html has a duplicate proof comment near the gauges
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
- 2026-11-17T05:00:16Z created
- 2026-12-03T17:28:25Z dropped: done on trunk: T-4868 (8572f85beb) stopped stations.py/design build baking numbers over placeholders; rune.py no longer exists in design/site; site/index.html has a single proof comment (line 420)
## Follow-ups captured
