---
id: T-4897
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:58Z
updated: 2026-11-28T03:06:15Z
done_in: T-6698
---
# run.py's class kill paths (~2763, ~2768) swallow every killpg OSError but ESRCH/EPERM…
## Raw request
> run.py's class kill paths (~2763, ~2768) swallow every killpg OSError but ESRCH/EPERM handling, hiding the failure T-4829 made visible in the orphan path; and the runner's cache may report a class green at the same code after run.py's helpers changed — check the cache key covers run.py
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
- 2026-11-17T11:32:58Z created
- 2026-11-26T01:50:31Z batched into T-6698
- 2026-11-28T03:06:15Z done in T-6698 (batch)
## Follow-ups captured
