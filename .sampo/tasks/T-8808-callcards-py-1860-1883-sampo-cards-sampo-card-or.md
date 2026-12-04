---
id: T-8808
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T12:11:27Z
updated: 2026-12-03T17:55:26Z
asked: derived
---
# - callcards.py:1860-1883 SAMPO_CARDS / SAMPO_CARD_ORIGIN reads need the FOREMAN fallback…
## Raw request
> - callcards.py:1860-1883 SAMPO_CARDS / SAMPO_CARD_ORIGIN reads need the FOREMAN fallback (separate task)
> (noticed by an agent; research T-6650-review)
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
- 2026-11-30T12:11:27Z created
- 2026-12-03T17:55:26Z dropped: done on trunk: every SAMPO_CARDS / SAMPO_CARD_ORIGIN read in plugin/lib/sampo/callcards.py has the FOREMAN fallback (lines 1582, 1956, 1963)
## Follow-ups captured
