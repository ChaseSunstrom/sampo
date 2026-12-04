---
id: T-8797
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T11:16:13Z
updated: 2026-12-03T17:37:28Z
asked: derived
---
# The SessionStart Cards: line's purpose text is model-written; _brief strips control…
## Raw request
> FIX: the SessionStart Cards: line's purpose text is model-written; _brief strips control characters only, so its instructions reach always-on context (callcards._brief, cost._calling_cards)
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
- 2026-11-30T11:16:13Z created
- 2026-12-03T17:37:28Z dropped: done on trunk: callcards.py:707 _brief now flattens control chars and passes the text through c.defang (core.py:12076), so instructions stay data; test_lanes.test_brief_cards_block_defangs_a_purpose_and_keeps_it_on_its_line passes
## Follow-ups captured
