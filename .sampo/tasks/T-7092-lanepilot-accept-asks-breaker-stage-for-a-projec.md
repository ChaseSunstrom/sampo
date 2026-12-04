---
id: T-7092
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: [T-7047]
source: discovered
created: 2026-11-27T02:42:56Z
updated: 2026-11-30T19:40:49Z
asked: derived
done_in: T-8269
---
# lanepilot._accept asks breaker.stage for a project from c.find_project(main), which is…
## Raw request
> FIX: lanepilot._accept asks breaker.stage for a project from c.find_project(main), which is None when main has none; the stage then fails before the accept runs. Give the land stage a null deadline when there is no project, or refuse with the reason.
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
- 2026-11-27T02:42:56Z created
- 2026-11-29T23:24:56Z batched into T-8269
- 2026-11-30T19:18:28Z found by T-8269 step 2: the breaker module (breaker.stage) is not on the trunk. It lives only on foreman/T-7047 (T-7047 blocked, unmerged): breaker.py stage() and lanepilot._accept's breaker.stage(c.find_project(main), 'land', tid=tid). Fix it in that branch once T-7047 lands, or with T-7047; the trunk's _accept does not call breaker
- 2026-11-30T19:18:29Z set depends_on=['T-7047']
- 2026-11-30T19:40:49Z done in T-8269 (batch)
## Follow-ups captured
