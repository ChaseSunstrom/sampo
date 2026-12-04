---
id: T-5617
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6688
---
# `sampo card bench RUN --ablate NAME` pairs the full deck against the deck without one…
## Raw request
> FEATURE: `sampo card bench RUN --ablate NAME` pairs the full deck against the deck without one card on the same exam scenarios (SAMPO_CARDS=off:NAME withholds only the named cards), so one card's effect gets its own sign test, and `sampo doctor` flags a card with at least 10 fresh calls and a pass rate under 0.3 as `retire?`
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: bench exists and is aggregate: callcards.bench (callcards.py:1648) runs an exam run's scenarios with all cards off then on (ARMS, :1468) through fm code on a local model, bench_summary (:1488) gives per-arm pass rate, mean tokens and one sign test (:1458); `enabled()` (callcards.py:1348) knows only on or off. The result so far is "not proven": cards off 11 of 30, on 10 of 30, tokens up on five of seven repos (research/callcards/slice.md:5, :22). Missing: per-card arms, real closed tasks or lead sessions as the arena, a no-card day, and any retire step (no retire, prune or unused logic in callcards, cardauthor or cardmine). An ablation pattern exists for rules and skills (night.py:84 next_lesion, `sampo evolve --target F --drop`), not for cards. Flag, never delete: removal is a state change for a person.
> CONTEXT: tier M; bench runs on the local model box, never on Claude usage
> DONE-WHEN: `SAMPO_CARDS=off:py-callers` withholds only that card from fm code's offer and `sampo card bench RUN --ablate py-callers --json` returns a paired summary for that card alone :: python3 plugin/tests/run.py test_callcards -k ablate
> DONE-WHEN: a card with 10 fresh calls and a pass rate under 0.3 appears as `retire?` in `sampo doctor` and is not removed :: python3 plugin/tests/run.py test_doctor -k retire_flag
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
- 2026-11-26T01:50:26Z batched into T-6688
## Follow-ups captured
