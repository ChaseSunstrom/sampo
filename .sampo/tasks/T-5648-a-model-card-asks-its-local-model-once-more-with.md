---
id: T-5648
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-29T17:02:20Z
done_in: T-6815
---
# A model card asks its local model once more, with the validator's message, when the…
## Raw request
> FEATURE: A model card asks its local model once more, with the validator's message, when the answer breaks its output schema, and returns one result
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards._model_step (callcards.py:944-979) validates the answer (:973) and returns generator_failed with the schema message to the caller, who spends a turn; artfill.fill_slots already retries twice with the refusal text (T-4994); the schema already goes to openai-kind profiles as a json_schema response format (callcards.py:884, models.py:1417); `card go` is not an action (argparse choices list, show, call, test, rank, bench, author, grow); smith.cards_note (smith.py:4104-4112) puts input types in prose only; the bench logged 77 local-model card calls, 15 failed (research/callcards/*.jsonl).
> CONTEXT: tier S; `card go` (pick, fill, call in one verb) waits until a card has a recorded real call
> DONE-WHEN: with injected replies [bad, good] a model card call returns facts after two asks, [bad, bad] returns generator_failed holding one validator message, and Session MODEL_CALLS (callcards.py:859) counts both asks :: python3 plugin/tests/run.py test_callcards -k model_retry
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
