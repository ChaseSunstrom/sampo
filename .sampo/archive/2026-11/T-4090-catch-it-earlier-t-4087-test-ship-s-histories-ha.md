---
id: T-4090
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T16:06:47Z
updated: 2026-11-09T16:09:02Z
---
# Catch it earlier (T-4087): test_ship's histories had no merge whose change came wholly…
## Raw request
> T-4087 (FIX: sampo ship refuses when a commit's cherry-pick onto main comes out empty (main already has its change, or a merge changes nothing): the rebuilt T-3482 merge 0c9ebfa1 (its lane came in through T-4057 first) stopped every land's ship on 2026-11-09) wasn't caught before it shipped: test_ship's histories had no merge whose change came wholly from its second parent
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
- 2026-11-09T16:06:47Z created
- 2026-11-09T16:09:02Z dropped: duplicate: the auto-captured catch-it-earlier note for T-4087; its test now has that merge
## Follow-ups captured
