---
id: T-8263
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:21:24Z
updated: 2026-12-01T22:30:39Z
asked: derived
done_in: T-8403
---
# fm run --task T-N refuses with 'another fm run is already working' while the queue…
## Raw request
> FIX: fm run --task T-N refuses with 'another fm run is already working' while the queue runner runs, so the lead's urgent pipeline fix (T-8258, the land stop on 37 lanes, 2026-11-29 17:20) cannot start until a queue slot frees; a --task run beside the queue runner should take one of its free slots or run as its own lane, holding the same scope checks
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
- 2026-11-29T23:21:24Z created
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:39Z done in T-8403 (batch)
## Follow-ups captured
