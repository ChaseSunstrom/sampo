---
id: T-5655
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
# `sampo card bench --by model` reports each model's lift on its own line, and calls.jsonl…
## Raw request
> FEATURE: `sampo card bench --by model` reports each model's lift on its own line, and calls.jsonl rows name the model and the caller kind
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: bench rows carry the model (callcards.py:1488 bench_summary pairs per run, scenario and model) but the summary pools every model into one verdict; all 141 recorded rows (research/callcards/pilot.jsonl, t3181-pilot.jsonl, t4838-bench.jsonl) are jarvis-nothink, so no tier contrast exists; calls.jsonl rows (callcards.py:1216) have no caller or model; card.json has no tier (callcards.py:169 _load); jarvis profiles are 27b and 35b, the gpu-* ones 4b to 20b (models.json).
> CONTEXT: tier S; changes the same row as the card-version task, do them together
> DONE-WHEN: `sampo card bench --by model` prints pairs, wins, losses, p and a verdict per model, and a model with fewer than 10 pairs says "not enough" :: python3 plugin/tests/run.py test_callcards -k bench_by_model
> DONE-WHEN: calls.jsonl rows hold caller (smith, harness or cli) and, for model cards, the model :: python3 plugin/tests/run.py test_callcards -k caller_row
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
