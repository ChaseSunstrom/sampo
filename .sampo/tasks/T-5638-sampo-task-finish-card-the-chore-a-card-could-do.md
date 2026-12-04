---
id: T-5638
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
done_in: T-6817
---
# `sampo task finish --card "<the chore a card could do next time>"` files a card request…
## Raw request
> FEATURE: `sampo task finish --card "<the chore a card could do next time>"` files a card request from the finished task for the local writers
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: repeats.py:284 forge drafts scripts and skills, not cards; cardauthor.py:361 author turns any text request into a gated card but no close-time hand-off files one (requests.jsonl: 92 rows, none from a task; canary author, forge found); `sampo card author` already works mid-task. Lead effect: a one-flag hand-off at the close the lead runs anyway; later the chore is one call instead of hand work.
> NEVER: write file text, paths or the task's raw request into requests.jsonl; title, task id and the flag's one line only
> DONE-WHEN: `sampo task finish ID --card "rename a symbol across files"` appends one request {source: teach_back, title, why: ID} exactly once, and `sampo card grow --no-mine --ideas 0` finds it pending :: python3 plugin/tests/run.py test_cardmine -k teach_back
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
