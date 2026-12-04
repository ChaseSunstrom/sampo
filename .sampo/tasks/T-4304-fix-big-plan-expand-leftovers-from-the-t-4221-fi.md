---
id: T-4304
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:47:11Z
updated: 2026-11-28T11:45:43Z
done_in: T-6736
---
# FIX: big-plan expand leftovers from the T-4221 fix (its builder's notes): a sibling's…
## Raw request
> FIX: big-plan expand leftovers from the T-4221 fix (its builder's notes): a sibling's own depends_on keeps the old id of a child that was deleted and made again; _shared compares every pair of blocks times every pair of files (slow at 200 blocks: index files by normalised path and glob first); a dry run does not say that a lost Children record would be rewritten.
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
- 2026-11-11T16:47:11Z created
- 2026-11-11T16:56:00Z also: sampo big expand prints 'N milestone(ren)' for a GIANT's children (the plural of 'child(ren)' pasted onto 'milestone'): say 'milestone(s)'
- 2026-11-26T01:50:51Z batched into T-6736
- 2026-11-28T11:45:43Z done in T-6736 (batch)
## Follow-ups captured
