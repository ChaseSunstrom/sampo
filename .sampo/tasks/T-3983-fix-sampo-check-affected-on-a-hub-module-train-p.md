---
id: T-3983
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T18:54:53Z
updated: 2026-12-01T04:17:15Z
done_in: T-6649
---
# FIX: sampo check --affected on a hub module (train.py, lanes.py) pulls ~260 test…
## Raw request
> FIX: sampo check --affected on a hub module (train.py, lanes.py) pulls ~260 test modules, passes run.py's deadline at load ~30 and exits 124 after ~20 min with no progress line, so builders can't record a passing affected run (T-3963 and T-3973 both on 2026-11-08); cap or rank the affected set for hubs and print progress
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
- 2026-11-08T18:54:53Z created
- 2026-11-08T18:58:35Z also: T-3960's builder reported and its lane was accepted while its sampo check --affected kept running 22 min (killed by hand); T-3973's and T-3954's builders polled theirs in sleep loops for 20+ min. An affected run should end with its builder or report a test-slot wait with elapsed time
- 2026-11-26T01:50:04Z batched into T-6649
- 2026-12-01T04:17:15Z done in T-6649 (batch)
## Follow-ups captured
