---
id: T-5616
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
# Every card call's ledger row records the hand path it replaced (calls and tokens, from…
## Raw request
> FEATURE: every card call's ledger row records the hand path it replaced (calls and tokens, from the card's `hand` estimate), so a card's saving is a number, and `sampo card stats` prints calls, tokens saved and break-even per card
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: text() (callcards.py:1440) returns only the facts or the diff, and the row _record_call writes (callcards.py:1210) has no hand-path field; card.json has no by-hand equivalent (fields: name, kind, read, purpose, examples, inputs, files); commits carry only Foreman-Task trailers (core.task_trailers, used by graph.py:68), no Card: trailer; admission has no by-hand check: cardauthor's PROPOSE_SYSTEM only tells the writer to propose cards "a model could get wrong by hand" (cardauthor.py:70) and the gate is tests plus a unique name (cardauthor.py:241). A printed receipt costs about 25 tokens per call, so write it to the ledger and show it in `sampo card stats`, not in every result.
> CONTEXT: tier S
> DONE-WHEN: a call to a card whose card.json has `hand: {calls, tokens}` writes hand_calls and hand_tokens into its calls.jsonl row, and a card with no `hand` writes none :: python3 plugin/tests/run.py test_callcards -k hand_receipt
> DONE-WHEN: `sampo card stats` prints one line per card: calls, pass rate, tokens saved (hand_tokens minus result tokens) :: python3 plugin/tests/run.py test_callcards -k card_stats
> SKIP: the Card: commit trailer (it needs a commit hook and its own review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
- the Card: commit trailer (it needs a commit hook and its own review)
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
