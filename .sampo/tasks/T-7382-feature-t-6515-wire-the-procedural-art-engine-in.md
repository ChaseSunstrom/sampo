---
id: T-7382
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T14:45:53Z
updated: 2026-12-03T18:01:41Z
asked: derived
done_in: T-6855
---
# FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls…
## Raw request
> FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls artkit.engine_body(kind, subject, T) from its subject's data (the engine ships unwired in T-6855)
> (a follow-up captured on T-6855)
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
- 2026-11-27T14:45:53Z created
- 2026-11-29T23:25:50Z batched into T-8317
- 2026-11-30T14:44:37Z unbatched: T-8317 was dropped
- 2026-12-03T18:01:41Z done in T-6855: done on trunk: plugin/cards/art-abstract/gen.py:120 calls engine_body from the subject's data (test_art_engine.py:110)
## Follow-ups captured
