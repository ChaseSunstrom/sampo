---
id: T-9905
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T05:06:23Z
updated: 2026-12-03T17:46:40Z
asked: derived
inferred_deps: [T-6673]
inferred_why: T-6673: named in its request
---
# The covers record (train.py ~5810, T-7232) is written when a lane is ready, before the…
## Raw request
> the covers record (train.py ~5810, T-7232) is written when a lane is ready, before the land trains it; a later park leaves a second land exiting covered 0. Write covers after the lane lands, or drop it on park
> (a follow-up captured on T-6673)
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
- 2026-12-02T05:06:23Z created
- 2026-12-03T17:46:40Z dropped: duplicate of T-9906: its fix (drop covers on any non-merged outcome, a park included) is the same change as this one
## Follow-ups captured
