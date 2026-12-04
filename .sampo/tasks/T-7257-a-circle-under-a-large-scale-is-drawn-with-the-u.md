---
id: T-7257
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:31:33Z
updated: 2026-12-03T17:33:30Z
asked: derived
---
# A circle under a large scale is drawn with the unscaled ring count, so it facets…
## Raw request
> FIX: a circle under a large scale is drawn with the unscaled ring count, so it facets (panelterm _shape lin branch ignores the transform's scale)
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
- 2026-11-27T08:31:33Z created
- 2026-12-03T17:33:30Z dropped: done on trunk: plugin/lib/sampo/panelterm.py:675 sizes the lin-branch ring count n from the scale s (math.ceil(2*pi*max(urx,ury)*s*1.5))
## Follow-ups captured
