---
id: T-5642
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-29T18:10:56Z
done_in: T-6689
---
# The Board's library part and the live flow count calling-card authoring runs (event…
## Raw request
> FIX: The Board's library part and the live flow count calling-card authoring runs (event cards_author)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:596 logs cards_author with admitted/rejected/calls, but board.py:27 GROWS and live.py:53 FLOW_OF know only cards_grow (smallcards.py:707) and board.py:139 part_library sums data["kept"], so a calling-card grow never appears in the hourly bar or recent runs (canary grow, part_library, GROWS found). Lead effect: none; it is the only place the user sees the factory.
> DONE-WHEN: a cards_author event with admitted ["a","b"] adds 2 to the current hour of part_library and a recent row labelled calling cards :: python3 plugin/tests/run.py test_board -k cards_author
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
- 2026-11-22T06:07:17Z created
- 2026-11-26T01:50:27Z batched into T-6689
- 2026-11-29T18:10:56Z done in T-6689 (batch)
## Follow-ups captured
