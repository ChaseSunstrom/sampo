---
id: T-5652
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
# A card call's JSON result and its calls.jsonl row carry the card version and the files…
## Raw request
> FEATURE: A card call's JSON result and its calls.jsonl row carry the card version and the files read, and a write card must be idempotent to be admitted
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: the card digest exists (callcards.py:116 _digest, :200) and keys the cache with every file's hash (:1163 _key), so a cached hit cannot be stale, but `_result` (:77), `sampo card show` (:1922) and `_record_call` (:1210) leave it out; text() (:1440) already marks "(cached)"; run_tests (:1754) calls each case once, so no write card was ever called twice; a tree-id helper exists (core.py:655 code_tree). Stamping the text would add tokens to every result.
> CONTEXT: tier S
> NEVER: add words to a card's text result
> DONE-WHEN: `sampo card call py-outline path=plugin/lib/sampo/artfill.py --json` holds digest (12 hex) and files_read, each calls.jsonl row holds digest, and the text form is byte-identical to today's :: python3 plugin/tests/run.py test_callcards -k stamp
> DONE-WHEN: a write card whose second applied call changes files again fails its admission test with a message naming the second call :: python3 plugin/tests/run.py test_callcards -k idempotent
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
