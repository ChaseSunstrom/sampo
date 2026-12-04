---
id: T-6223
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:14:35Z
updated: 2026-11-29T17:05:54Z
asked: derived
inferred_deps: [T-6184, T-6189]
inferred_why: T-6184: named in its request; T-6189: named in its request
done_in: T-6659
---
# The land merges a lane the pilot marked changes_asked: T-6184 merged at 06:12 with its…
## Raw request
> The land merges a lane the pilot marked changes_asked: T-6184 merged at 06:12 with its operator/maintainer findings open, and T-6189 is in train 2 with adversary/edge MEDIUMs open. The land's review check counts any review at the tip, so the pilot's 'changes needed' is dropped silently. The land holds a changes_asked lane at that tip; or, when every open finding is a LOW/MEDIUM test or doc gap (no adversary or edge finding), it lands with the findings filed as one follow-up task; and it says which in the land line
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
- 2026-11-23T06:14:35Z created
- 2026-11-23T06:14:43Z set type=FIX
- 2026-11-26T01:50:10Z batched into T-6659
- 2026-11-29T17:05:54Z done in T-6659 (batch)
## Follow-ups captured
