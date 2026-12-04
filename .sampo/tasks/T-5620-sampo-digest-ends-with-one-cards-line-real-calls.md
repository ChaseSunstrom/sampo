---
id: T-5620
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-29T17:02:20Z
done_in: T-6815
---
# `sampo digest` ends with one `cards:` line (real calls, tokens saved, asks of the period…
## Raw request
> FEATURE: `sampo digest` ends with one `cards:` line (real calls, tokens saved, asks of the period that matched no card) from the ledger, and prints nothing when there are no real calls
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cost.py:1478 cmd_digest prints done tasks, lessons, planned-vs-changed, survival, calibration and decisions (read live: no card line); `sampo cost --forecast` and T-4664 foresight cover usage windows and the user's next asks, not card savings. The data does not exist yet: calls.jsonl had no rows before the grounding probes, tokens saved needs the `hand` estimate (receipts task) and "which asks would have been cards" is the pick-miss rows (cardmine._pick_misses, cardmine.py:114; 35 rows in requests.jsonl carry text). A digest is read in full each time, so the line must stay under 160 characters and be absent when empty.
> CONTEXT: tier S; needs the ledger provenance and hand-receipt tasks first
> DONE-WHEN: with a seeded ledger `sampo digest --json` holds cards {calls, saved_tokens, missed_asks}, and with none it holds no cards key :: python3 plugin/tests/run.py test_cost -k digest_cards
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
- 2026-11-26T01:51:33Z batched into T-6815
- 2026-11-29T17:02:20Z done in T-6815 (batch)
## Follow-ups captured
