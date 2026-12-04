---
id: T-9710
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:14Z
updated: 2026-12-03T18:00:54Z
asked: derived
---
# Trunk turns red past green lanes: LIVE_SCANS (train.py:7915) is a hand list missing…
## Raw request
> trunk turns red past green lanes: LIVE_SCANS (train.py:7915) is a hand list missing test_killguard and test_context_tax; 112 land.log wall-ran-out extras left unrun; base-red forgiveness hides a growing regression (ContextTax 1200 to 1506); a conflicting behind-verify revert stops all merges (T-5518 recurrence, T-3923 a24ffcc2a)
> (a follow-up captured on T-5955)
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
- 2026-12-01T22:17:14Z created
- 2026-12-03T18:00:54Z dropped: duplicate of T-9056: same four-part request (live-gate scan list, unrun extras, base-red forgiveness, conflicting behind-verify reverts), T-9056 is planned; LIVE_SCANS (train.py:8040) still a hand list, also T-8638/T-8665
## Follow-ups captured
