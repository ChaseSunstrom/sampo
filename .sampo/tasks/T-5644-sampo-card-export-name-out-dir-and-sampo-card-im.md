---
id: T-5644
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:33Z
batched_in: T-6814
---
# `sampo card export NAME --out DIR` and `sampo card import DIR` move a card between…
## Raw request
> FEATURE: `sampo card export NAME --out DIR` and `sampo card import DIR` move a card between machines with a digest manifest and a fresh jailed test run before admission
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:99 card_dirs already shares cards across a machine's projects (unsigned) and _digest (callcards.py:116) plus cardauthor._try/_gate (cardauthor.py:275, :241) are the pieces for a verified import; rune.py:1632 _refresh_cards is for prose cards (canary card_dirs, _digest found). Lead effect: none direct. Signing is deferred: proof is the card's own tests passing in this machine's jail, not a key.
> NEVER: admit an imported card on its digest alone; its own tests must pass here
> DONE-WHEN: export then import into an empty store reproduces the digest, and an imported card with a tampered gen.py is rejected with the failing case :: python3 plugin/tests/run.py test_callcards -k exchange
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
- 2026-11-26T01:51:33Z batched into T-6814
## Follow-ups captured
