---
id: T-5615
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
# `sampo card value` ranks cards by whether their result ended the question: of the calls…
## Raw request
> FEATURE: `sampo card value` ranks cards by whether their result ended the question: of the calls in recorded sessions, the share with no Read or Grep of the same file in the next 3 tool calls, with median result bytes
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo cost --sessions` already counts a session's turns by what started them (T-4815) and the context per turn; hooks.py:5028 records a tool event per call (tool, target cut to 120 characters, ok), so a `sampo card call NAME` Bash target and a later Read or Grep of the same path are visible; cardmine._tool_sequences (cardmine.py:219) reads the same events but keeps only tool names; replay.events (replay.py:55) carries the result text for sizes. No card-by-turn join exists: grep for saved, break-even or turns in callcards.py finds none.
> CONTEXT: tier M
> DONE-WHEN: `sampo card value --json` gives per card calls, enders, re_reads and median_result_bytes from a fixture session log :: python3 plugin/tests/run.py test_callcards -k value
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
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
