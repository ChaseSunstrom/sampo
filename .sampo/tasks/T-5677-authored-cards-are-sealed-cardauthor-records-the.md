---
id: T-5677
type: FEATURE
tier: L
status: captured
priority: normal
scope: [plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# Authored cards are sealed: cardauthor records the admitted card's digest and a card…
## Raw request
> FEATURE: Authored cards are sealed: cardauthor records the admitted card's digest and a card whose files differ from it is marked tampered and refused @plugin/lib/sampo/cardauthor.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C61, saving 1) callcards._digest (callcards.py:116) hashes a card folder at load but only feeds the cache key (:1163); authored.jsonl rows hold no digest, so a hand edit of state/callcards/cards/* is re-digested and run; card.json has no version or requires key; run_tests (callcards.py:1754) is scheduled by nothing for authored cards (night.py:104); mcp.py has no card tools to supervise. Tier hint: S.
> DONE-WHEN: an authored card whose gen.py was edited after admission is refused with `tampered` naming the card :: python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
