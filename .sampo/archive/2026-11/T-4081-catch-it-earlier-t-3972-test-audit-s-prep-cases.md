---
id: T-4081
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T15:19:51Z
updated: 2026-11-09T15:20:23Z
---
# Catch it earlier (T-3972): test_audit's prep cases never had a lane branch merged into…
## Raw request
> T-3972 (audit prep diffs a merged lane's base to tip, not an empty diff) wasn't caught before it shipped: test_audit's prep cases never had a lane branch merged into HEAD; T-3968's tests covered the close's reading of a merged lane, not prep's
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
- 2026-11-09T15:19:51Z created
- 2026-11-09T15:20:23Z dropped: duplicate: the catch-it-earlier capture of T-3972, covered by its own regression test
## Follow-ups captured
