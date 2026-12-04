---
id: T-5406
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-20T10:38:39Z
updated: 2026-11-27T14:08:23Z
finder: headroom
find_key: headroom:plugin/lib/sampo/shade.py:NOT_HERE:texturecube
done_in: T-6654
---
# gap: plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureCube: GLSL built-in texture sampling function absent…
## Raw request
> Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureCube: GLSL built-in texture sampling function absent from the list alongside other texture queries.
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
- 2026-11-20T10:38:39Z created
- 2026-11-26T01:50:07Z batched into T-6654
- 2026-11-27T14:08:23Z done in T-6654 (batch)
## Follow-ups captured
