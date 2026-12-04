---
id: T-7785
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T00:27:41Z
updated: 2026-12-01T22:30:39Z
asked: derived
done_in: T-8403
---
# Sampo recover restarts the land and runner with their original argv but sends their…
## Raw request
> FIX: sampo recover restarts the land and runner with their original argv but sends their output to recover.log, not land.log or the run log, so keepers and operators read stale logs; and a recovered land's argv still reads 'lane land T-6413 --dry' while it trains for real. Log each job to its own log and record the argv it actually runs.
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
- 2026-11-29T00:27:41Z created
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:39Z done in T-8403 (batch)
## Follow-ups captured
