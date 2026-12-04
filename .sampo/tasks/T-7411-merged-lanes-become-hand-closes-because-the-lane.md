---
id: T-7411
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T17:27:15Z
updated: 2026-11-30T07:58:50Z
asked: derived
done_in: T-8418
---
# Merged lanes become hand closes because the lane cannot be removed: Sampo's own ignored…
## Raw request
> FIX: merged lanes become hand closes because the lane cannot be removed: Sampo's own ignored ANDON.md, or leftover uncommitted files in the lane (11:18 land: T-7148, T-7339 and 8 more). lane rm removes files Sampo itself wrote and commits or archives a merged lane's leftovers, so no merged lane needs the lead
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
- 2026-11-27T17:27:15Z created
- 2026-11-29T23:27:52Z batched into T-8418
- 2026-11-30T07:58:50Z done in T-8418 (batch)
## Follow-ups captured
