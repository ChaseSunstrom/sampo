---
id: T-5641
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
# `sampo card author --split` has a strong model write check.py and tests.json first and a…
## Raw request
> FEATURE: `sampo card author --split` has a strong model write check.py and tests.json first and a local model fill gen.py against them
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:346 _writers gives one writer the whole card per try and _gate (cardauthor.py:241) is the only judge; nothing separates checker from generator authorship (canary _writers, _gate found). Lead effect: none direct; the paid writer's output shrinks from a whole card to one short checker.
> DONE-WHEN: with a stub ask, author(..., split=True) asks the first writer for check.py and tests.json only, hands them verbatim to a local writer for gen.py, and the admitted card's check.py is byte-identical to the first reply :: python3 plugin/tests/run.py test_cardauthor -k split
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
