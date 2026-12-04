---
id: T-5636
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:34Z
inferred_deps: [T-3157]
inferred_why: T-3157: named in its request
batched_in: T-6816
---
# `sampo card prune` lists cards by zero calls or a low pass rate and retires them with an…
## Raw request
> FEATURE: `sampo card prune` lists cards by zero calls or a low pass rate and retires them with an undo, refusing to judge before calls exist
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:1230 call_stats and :1263 pass_rate already summarise state/callcards/calls.jsonl but no code retires, demotes or probates a card (canary call_stats found); calls.jsonl does not exist yet, so a zero-call rule today would retire all 73 cards; cost.py:2097 _prune is the pattern (propose, remove nothing); the only card-vs-plain evidence is 3/30 vs 4/30 (T-3157 log). Lead effect: small: keeps fm code's pick() list and the lead's `sampo card list` free of dead cards.
> NEVER: retire anything while calls.jsonl is missing or holds under 50 calls
> DONE-WHEN: with a fixture calls.jsonl, `sampo card prune --days 30` lists zero-call cards and cards under 0.3 pass rate with 5+ fresh runs and writes nothing, and with no calls.jsonl it says "not enough calls to judge" and exits 0 :: python3 plugin/tests/run.py test_callcards -k prune
> DONE-WHEN: `sampo card prune --apply` writes state/callcards/retired.json that cards(), pick and rank skip, and `sampo card prune --undo NAME` restores the card :: python3 plugin/tests/run.py test_callcards -k retired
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
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
