---
id: T-4354
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:05:41Z
updated: 2026-11-30T02:04:59Z
done_in: T-6741
---
# CLEAN: one reader for a big task's children. After T-4353 merged the three big-tier…
## Raw request
> CLEAN: one reader for a big task's children. After T-4353 merged the three big-tier branches there are three: big._have (T-4221: the children's own meta big_key + parent is the truth, the archive included, the Children record only adds), big.kids_of (T-4222: the Children record only; wave_state, unmet, _need_expanded, wave_line, task_run) and bigview._kids (T-4223: meta parent on live briefs, no archive). They differ for an archived child and for a child created just before a kill (before the parent's record was written): the wave then never sees it and all_landed never turns true. Make kids_of and _kids read through _have, passing the briefs the caller already holds (sampo next must not load the store again: T-4222 review finding 3), with a test per differing case on T-4221's fixtures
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
- 2026-11-11T18:05:41Z created
- 2026-11-26T01:50:53Z batched into T-6741
- 2026-11-30T02:04:59Z done in T-6741 (batch)
## Follow-ups captured
