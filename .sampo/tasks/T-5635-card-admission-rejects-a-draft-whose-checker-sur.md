---
id: T-5635
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:34Z
batched_in: T-6816
---
# Card admission rejects a draft whose checker survives mutation and quotes the surviving…
## Raw request
> FEATURE: Card admission rejects a draft whose checker survives mutation and quotes the surviving flips in the retry prompt
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:241 _gate has no checker-strength test (canary _gate, covered, CASES found); modmutate.py:49 mutants flips comparisons, booleans and int constants but only inside functions (_sites modmutate.py:18) while checkers are top-level scripts (plugin/cards/py-outline/check.py has 1 def), so a module-level mode comes first. Lead effect: none direct; keeps false-pass cards out so a call's facts can be trusted without a re-read.
> DONE-WHEN: a draft whose check.py accepts any facts, with three given cases still passing, is rejected with "check.py survives N of M flips" plus the lines, and the writer's retry prompt quotes them :: python3 plugin/tests/run.py test_cardauthor -k mutant
> DONE-WHEN: mutation of a draft is capped at 20 flips and 60 s and a timeout admits on the old gate with a logged note :: python3 plugin/tests/run.py test_cardauthor -k mutant_cap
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
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
