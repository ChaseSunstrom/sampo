---
id: T-6256
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T14:35:00Z
updated: 2026-11-23T14:38:00Z
asked: derived
base: a53e986d8f0e0a64fc2de6ce6e731fb217b4d4f5
ptier: small
ptier_why: claimed S
verified: strong
---
# Push foreman/build to main by hand: everything landed, past the red suite (user asked 2026-11-23 14:34 UTC: 'can you manually push to main? everything?')
## Raw request
> Push foreman/build to main by hand: everything landed, past the red suite (user asked 2026-11-23 14:34 UTC: 'can you manually push to main? everything?')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] origin/main has every landed commit of foreman/build by patch — verify with `sampo ship --check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo ship --check` → exit 0 · nothing to ship: origin main already has HEAD's changes after the last shipped commit a53e986d [ran] [tree c3b7195fcf48] [world c30dcdb9a4] (2026-11-23T14:37:52Z)
- (ac 1) `sampo ship --check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-23T14:37:52Z [ran] [tree c3b7195fcf48] [world c30dcdb9a4] (2026-11-23T14:37:58Z)
- (audit edge) `self: sampo ship --check exit 0 after the push; private-term scan ran before the push; foreman.shiptest restored to the full suite` → origin main moved during the run; ship re-picked onto it (no files overlapped) [tree c3b7195fcf48] (2026-11-23T14:37:58Z)
- (audit self) `self: sampo ship --check exit 0 after the push; private-term scan ran before the push; foreman.shiptest restored to the full suite` → no findings [tree c3b7195fcf48] (2026-11-23T14:37:58Z)
## Log
- 2026-11-23T14:35:00Z created
- 2026-11-23T14:35:02Z guard authorization added: publish
- 2026-11-23T14:37:32Z publish grant used by fm ship
- 2026-11-23T14:37:52Z start point recorded late (no focus had kept one): its diff starts at a53e986
- 2026-11-23T14:38:00Z done
## Follow-ups captured
