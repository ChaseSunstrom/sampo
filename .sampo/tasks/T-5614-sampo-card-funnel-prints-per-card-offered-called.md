---
id: T-5614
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
# `sampo card funnel` prints per card offered, called, passed and saved from one ledger…
## Raw request
> FEATURE: `sampo card funnel` prints per card offered, called, passed and saved from one ledger (an `offered` row written at every offer site), so the leak between offer and call is a number
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: stack cards already have this funnel: the ledger events lib_named (hooks.py:2693) and lib are counted by doctor.py:2989 ("cards named N, cards read M"). Calling cards: called and passed are in calls.jsonl (call_stats, callcards.py:1230); offered exists only as fm code's quiet note event (smith.py:4091, cards=names) and the bench rows' offered and card_calls (callcards.py:1586 bench_events); nothing offers a calling card to the lead, so its offered count is 0 until the wiring tasks land. saved needs the `hand` estimate. Log `card_offered` (names, surface) with c.log_event at each offer site.
> CONTEXT: tier M; needs the ledger provenance task first
> DONE-WHEN: `sampo card funnel --json` lists each card with offered, called, passed and leak (offered minus called) from a seeded ledger :: python3 plugin/tests/run.py test_callcards -k funnel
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
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
