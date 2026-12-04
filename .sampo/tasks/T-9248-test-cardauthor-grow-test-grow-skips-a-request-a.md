---
id: T-9248
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:55:20Z
updated: 2026-12-03T17:38:32Z
asked: derived
inferred_deps: [T-6816]
inferred_why: T-6816: named in its request
---
# test_cardauthor.Grow.test_grow_skips_a_request_a_card_already_covers is red at HEAD too:…
## Raw request
> FIX: test_cardauthor.Grow.test_grow_skips_a_request_a_card_already_covers is red at HEAD too: 'count the words of a text file' scores 0.497 against the count-words card, under COVER_FLOOR 0.5 (found while finishing T-6816)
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
- 2026-12-01T04:55:20Z created
- 2026-12-03T17:38:32Z dropped: duplicate of T-9300: planned task covering the red test_cardauthor.Grow (same 0.497 vs COVER_FLOOR 0.5 case; also T-10174)
## Follow-ups captured
