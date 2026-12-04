---
id: T-5622
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-30T12:02:26Z
done_in: T-6813
---
# The Board's calling-card panel gets a health row: one cell per card coloured by its last…
## Raw request
> FEATURE: the Board's calling-card panel gets a health row: one cell per card coloured by its last ledger class (pass green, check_failed or failed red, never called grey), read from calls.jsonl only so no card runs per snapshot
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: board.py:139 part_library returns only {calling: count, hourly, recent}; board.js:150 LIB_GRIDS draws one bar per grid (cards, ui, moons, calling): no per-card cell, click, light-up or drop target exists (grep health in board.py: 0); the per-card classes are in callcards.call_stats (callcards.py:1230). The live snapshot must never block on slow stats (T-4071; board.py:29 SLOW gives library a 30 s TTL), so health comes from the ledger and a cached test result, never from running a card. No lead tokens saved: user-facing.
> CONTEXT: tier M
> DONE-WHEN: part_library(p) returns health [{card, last_class, calls}] for every card from a seeded ledger, runs no card, and stays inside its 30 s budget on the 74-card deck :: python3 plugin/tests/run.py test_board -k library_health
> SKIP: one-click run and file drop (they run a confined generator from a web request and need their own guard review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
- one-click run and file drop (they run a confined generator from a web request and need their own guard review)
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
