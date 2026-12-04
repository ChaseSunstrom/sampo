---
id: T-5632
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:34Z
batched_in: T-6816
---
# Every non-ok card result carries retry_safe and one next line, and text() prints that…
## Raw request
> FEATURE: Every non-ok card result carries retry_safe and one next line, and text() prints that line instead of a status taxonomy
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:77 _result has no retry flag or next step and the advice is prose in Session._call, the closed result and text() (callcards.py:1440); statuses are already stable (canary _result, Session, text found). Lead effect: at most one line per failed call and no second call to learn whether a retry is safe.
> DONE-WHEN: each status in {bad_input, stale, checker_failed, generator_failed, timeout, environment, confinement, closed, repeat, no_card} returns a boolean retry_safe and a next line of at most 120 characters, and text() ends a failure with `next: ...` :: python3 plugin/tests/run.py test_callcards -k next_step
> DONE-WHEN: `sampo card call py-outline path=nofile.py --json` prints retry_safe false and a next line naming the nearest valid file or the plain tool to use :: sampo card call py-outline path=nofile.py --json | grep -c '"retry_safe"'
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
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
