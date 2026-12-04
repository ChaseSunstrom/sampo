---
id: T-8193
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T19:44:09Z
updated: 2026-11-29T19:44:09Z
asked: derived
inferred_deps: [T-6309]
inferred_why: T-6309: named in its request
---
# Sampo-fast answers lead Reads before Python, so T-6309's scout streak never counts them…
## Raw request
> FIX: sampo-fast answers lead Reads before Python, so T-6309's scout streak never counts them and a lead reading only through fast Reads never gets the streak note: count the Read streak in sampo-fast too (same .scout file format as hooks._scout_count), with a test_fast_equiv equivalence test; also note in the MIRRORS comment that _scout_count/_scout_load are not mirrored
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
- 2026-11-29T19:44:09Z created
## Follow-ups captured
