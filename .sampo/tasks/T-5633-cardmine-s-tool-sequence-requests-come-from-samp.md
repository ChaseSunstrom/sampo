---
id: T-5633
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# Cardmine's tool_sequence requests come from `sampo repeats --sequences` rows, so each…
## Raw request
> FEATURE: cardmine's tool_sequence requests come from `sampo repeats --sequences` rows, so each names real call shapes and ranks by calls saved
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardmine.py:219 _tool_sequences sees only tool names ("tool sequence: Grep Read Edit") and filed 0 of the 92 requests, while repeats.py:193 sequences returns ranked routines with normalised shapes and saved = count x (calls - 1); the top ones today are sampo bookkeeping and pgrep/tail waits, so card-shaped routines (they read or rewrite a file) need a filter. Lead effect: the cards built target the lead's actual multi-call routines.
> NEVER: copy example text, paths or file names into requests.jsonl (cardmine.py header: aggregates and shapes only; a test plants a secret in every source)
> DONE-WHEN: with transcripts holding one 4-call file-reading routine in 5 sessions, mine() files one request naming its command shapes with saved >= 15, ranked above a routine that saves 2 :: python3 plugin/tests/run.py test_cardmine -k sequence
> DONE-WHEN: a routine whose steps are only sampo bookkeeping verbs or pgrep/tail waits files no request :: python3 plugin/tests/run.py test_cardmine -k bookkeeping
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
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
