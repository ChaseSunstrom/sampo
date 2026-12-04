---
id: T-5637
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
inferred_deps: [T-3157]
inferred_why: T-3157: named in its request
done_in: T-6817
---
# `sampo task new` names the calling cards that fit the task in one line, or files a card…
## Raw request
> FEATURE: `sampo task new` names the calling cards that fit the task in one line, or files a card request when none fit
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:1739 pick ranks cards lexically (LEXICAL_FLOOR 0.15) and files a miss, but only fm code calls it (smith.py:4082 offered()); task creation does not, and no skill, rule, hook or agent in plugin/ mentions `sampo card` (canary pick, offered, coverage found), so the lead never learns a card exists; the only measured gain is still unproven (3/30 vs 4/30, T-3157 log). Lead effect: one line of about 25 tokens per new task, the single door to any card.
> NEVER: file a miss when `sampo sensitive` is on, or store more than pick's existing 2000-character cap
> DONE-WHEN: `sampo task new "outline plugin/lib/sampo/callcards.py" ...` prints a line `cards: py-outline (sampo card call py-outline path=...)` and a task no card fits prints `cards: none fit (filed)` once :: python3 plugin/tests/run.py test_callcards -k plan_gap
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
