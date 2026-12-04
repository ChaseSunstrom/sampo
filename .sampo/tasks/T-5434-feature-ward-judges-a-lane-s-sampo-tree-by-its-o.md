---
id: T-5434
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-21T15:27:54Z
updated: 2026-11-26T01:50:11Z
batched_in: T-6661
---
# FEATURE: Ward judges a lane's Sampo tree by its own writer index: since T-4930 a python…
## Raw request
> FEATURE: Ward judges a lane's Sampo tree by its own writer index: since T-4930 a python read run from a lane's plugin/lib (cd LANE/plugin/lib && python3 -c 'from sampo.core import fit…') is refused because the run folder's sampo isn't the installed tree. When the run folder is a git worktree of this repo (a lane or agent worktree), index that tree (detached build, its own stamp) and judge by it; a planted tree elsewhere stays refused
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
- 2026-11-21T15:27:54Z created
- 2026-11-26T01:50:11Z batched into T-6661
## Follow-ups captured
