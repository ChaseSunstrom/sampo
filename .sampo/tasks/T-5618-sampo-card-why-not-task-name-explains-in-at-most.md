---
id: T-5618
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# `sampo card why-not "<task>" NAME` explains in at most 6 lines why a card did not rank…
## Raw request
> FEATURE: `sampo card why-not "<task>" NAME` explains in at most 6 lines why a card did not rank (score against the floor, the shared words and the missing ones with their idf weight), and an offer the agent did not call is recorded with the skip reason when it gives one
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: the loop for missed requests is built: pick files a miss (callcards.py:1739) and bench failures (_file_miss, :1632), cardmine.mine (cardmine.py:296; sources pick_miss, bench_fail, fix_repeat, tool_sequence) turns them into requests and `sampo card grow` authors cards (cardauthor.grow, :518): not new. Missing: `rank` prints only a score and a fits mark (callcards.py:1861, floor 0.15) with no word-level reason; "offered but not called" is visible only in bench rows (bench_events, callcards.py:1586: offered and card_calls) and fm code's quiet note (smith.py:4091); no skip reason is recorded anywhere. Do not ask a model for the reason: compute it from scorer's idf (callcards.py:1702).
> CONTEXT: tier S
> DONE-WHEN: `sampo card why-not "who calls parse" py-outline` prints the score, the floor and the shared and missing words in at most 6 lines, and a card that fits says so :: python3 plugin/tests/run.py test_callcards -k why_not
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
