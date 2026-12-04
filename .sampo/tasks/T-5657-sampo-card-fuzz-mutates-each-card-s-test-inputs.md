---
id: T-5657
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-29T17:02:20Z
done_in: T-6815
---
# `sampo card fuzz` mutates each card's test inputs and files, and `sampo night` files…
## Raw request
> FEATURE: `sampo card fuzz` mutates each card's test inputs and files, and `sampo night` files each distinct generator crash as a FIX, as spar does for hooks
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: spar.py (T-3281) fuzzes hook payloads nightly at idle priority and files each traceback once per signature; drill.py (T-1669) is the chaos day in a temp home; `sampo bench guard --mutate` mutates the guard; no fuzz or honeypot code exists for cards (callcards.py, test_callcards.py); a card whose generator crashes on an odd file returns generator_failed to the model that called it.
> CONTEXT: tier M
> DONE-WHEN: a card whose generator raises on an empty file is reported once with its seed and a replay line, a clean card reports none, and every mutant runs under the same jail as a call :: python3 plugin/tests/run.py test_callcards -k card_fuzz
> DONE-WHEN: `sampo night --dry-run` lists a "card fuzz" job at 0.00 USD :: sampo night --dry-run | grep -q "card fuzz"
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
- 2026-11-26T01:51:33Z batched into T-6815
- 2026-11-29T17:02:20Z done in T-6815 (batch)
## Follow-ups captured
