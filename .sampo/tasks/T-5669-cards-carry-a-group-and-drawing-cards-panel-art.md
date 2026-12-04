---
id: T-5669
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# Cards carry a group, and drawing cards (panel-*, art-*) stay out of the default rank and…
## Raw request
> FEATURE: Cards carry a group, and drawing cards (panel-*, art-*) stay out of the default rank and pick unless the request names drawing @plugin/lib/sampo/callcards.py
> CONTEXT: (C43, saving 3) no card.json key names a group (73 cards); 31 of 37 shipped cards are drawing cards; `sampo card rank "fix the failing test in the lane queue"` puts panel-lanes second at 0.199, over LEXICAL_FLOOR 0.15 (callcards.py:61, rank :1723, pick :1739), so fm code is offered a drawing card for a coding task. Screenshot diff (shot.py:539 over img.py:250), a11y audit (design.py:2133) and SVG grading (panelkit.py:2779, artkit.py:221) already exist as verbs and card checkers. Tier hint: S.
> DONE-WHEN: the coding-task rank lists no drawing card and "draw an architecture panel" still ranks panel-arch first :: python3 plugin/tests/run.py test_callcards -k drawing_group_out_of_default_rank
> DONE-WHEN: `sampo card rank` for a coding request shows no panel- or art- line :: ! sampo card rank "fix the failing test in the lane queue" | grep -q -E "panel-|art-"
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
