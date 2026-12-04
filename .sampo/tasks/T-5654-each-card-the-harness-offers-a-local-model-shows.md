---
id: T-5654
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
done_in: T-6817
---
# Each card the harness offers a local model shows one example call lifted from its own…
## Raw request
> FEATURE: Each card the harness offers a local model shows one example call lifted from its own tests
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: smith.cards_note (smith.py:4098-4120) lists a card's purpose and input types only; card.json examples are used just for ranking (callcards.py:1699 _card_text); tests.json already holds passing inputs per card (callcards.py:1754 run_tests); the bench logged 77 local-model card calls with 15 failed (19%); calls.jsonl deliberately holds no inputs (callcards.py:1210), so appending each passing call to tests.json would put file text in a repo file, and Smith journals already export as SFT data (traces.py:1-4) for the distillation half.
> CONTEXT: tier S
> DONE-WHEN: the offered-cards note carries one `example: {...}` line per card whose first passing case has inputs under 120 characters, none otherwise, and no other line changes :: python3 plugin/tests/run.py test_smith_cards -k example_call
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
- 2026-11-26T01:51:34Z batched into T-6817
- 2026-12-01T04:24:08Z done in T-6817 (batch)
## Follow-ups captured
