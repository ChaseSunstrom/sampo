---
id: T-5639
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# Cardmine files one card request per `avoid` rule of the stack cards matching the…
## Raw request
> FEATURE: cardmine files one card request per `avoid` rule of the stack cards matching the project's stack, each carrying the card name, section and licence class
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: stack cards have an `avoid` section (sampo lib show NAME --section avoid), lib.py:597 _licence_class gives provenance for library sources, and cardauthor.author turns a one-line request into a gated checker card; cardmine.py:51 SOURCES has no rule source (canary _licence_class, SOURCES found). Lead effect: indirect: a checker card replaces reading a stack card's review list, once cards are wired for the lead (C31).
> NEVER: request a rule from a source whose licence class is not open, or copy more than the rule's one line
> DONE-WHEN: with a fixture stack card of three avoid rules, mine() files three stack_rule requests that name card, section and licence, and a second run files none :: python3 plugin/tests/run.py test_cardmine -k stack_rule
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
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
