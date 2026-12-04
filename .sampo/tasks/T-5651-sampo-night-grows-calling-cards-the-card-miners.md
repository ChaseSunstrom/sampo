---
id: T-5651
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:33Z
batched_in: T-6814
---
# `sampo night` grows calling cards: the card miners file requests, local writers author…
## Raw request
> FEATURE: `sampo night` grows calling cards: the card miners file requests, local writers author them overnight, and the Board and digest show what was admitted
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo card grow` (callcards.py:1904 -> cardauthor.grow, cardauthor.py:518) mines requests (cardmine.py:299) and authors them with local writers, but night.jobs (night.py:104-155) schedules moons grow (:125) and "cards grow" (:131), which is `playbooks small grow` (smallcards, another store), never `card grow`; the ledger holds 6 cards_author events against 16 cards_grow; board.GROWS (board.py:27) charts cards_grow and moons_grow only; state/callcards holds 67 authored rows (36 admitted, 22 unfit, 6 rejected, 3 covered) and 92 requests; moonscale._locals (moonscale.py:617) already includes own profiles; selection, a shadow lane and generator self-heal have no code.
> CONTEXT: tier S
> DONE-WHEN: `sampo night --dry-run` lists a "card author" job at 0.00 USD when a local or own model answers and card requests are pending, and none for a sensitive project or with no pending request :: python3 plugin/tests/run.py test_night -k card_author
> DONE-WHEN: the Board library part counts cards_author events in its hourly kept chart :: python3 plugin/tests/run.py test_board -k cards_author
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
- 2026-11-26T01:51:33Z batched into T-6814
## Follow-ups captured
