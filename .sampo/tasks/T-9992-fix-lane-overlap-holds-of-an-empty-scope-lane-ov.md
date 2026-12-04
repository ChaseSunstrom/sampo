---
id: T-9992
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/lane_overlap.py]
depends_on: []
source: discovered
created: 2026-12-02T09:51:16Z
updated: 2026-12-03T17:32:04Z
asked: derived
---
# FIX: lane_overlap.holds of an empty-scope lane over 5000 changed lines holds nothing…
## Raw request
> FIX: lane_overlap.holds of an empty-scope lane over 5000 changed lines holds nothing silently; the unscanned cap drops names that holds could still list (uncapped git diff --name-only -z for holds only, overlap keeps the cap) (T-5703 review)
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
- 2026-12-02T09:51:16Z created
- 2026-12-03T17:32:04Z dropped: done on trunk: lane_overlap.py:73-84 facts() names every changed file (uncapped -z name list) before the MAX_LINES cut, and holds() reads those names even for an unscanned lane
## Follow-ups captured
