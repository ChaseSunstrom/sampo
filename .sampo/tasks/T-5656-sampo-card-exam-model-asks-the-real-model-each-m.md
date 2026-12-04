---
id: T-5656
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
# `sampo card exam MODEL` asks the real model each model card's cases and records pass or…
## Raw request
> FEATURE: `sampo card exam MODEL` asks the real model each model card's cases and records pass or fail per model and card, and a model that failed a card is not asked for it
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: model-card tests run on canned replies (callcards.py:1773 inject_model=case.get("model_reply")), so no card was ever checked on a real model; only one model card (pick-function) and one chain (locate-function) exist; louhi.bench_due (louhi.py:1819) runs a per-backend bench once per Rune generation, not per card or per new model id; bench.recommend (bench.py:858) picks Claude tiers; localruns.classify_stop already says "a bigger local model for that step" for a model fault; nothing named licence or certification exists.
> CONTEXT: tier M; the typed-result comprehension exam, card-only smith mode and the pull-next recommendation wait until exam rows exist
> DONE-WHEN: `sampo card exam jarvis-nothink --json` runs each model card's cases with the real model (not model_reply) and writes state/callcards/exam.json as {model: {card: {result, at, digest}}} :: python3 plugin/tests/run.py test_callcards -k card_exam
> DONE-WHEN: `_ask` (callcards.py:863) skips a model whose last exam of that card, at the card's current digest, failed, and the environment message says so :: python3 plugin/tests/run.py test_callcards -k exam_skips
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
