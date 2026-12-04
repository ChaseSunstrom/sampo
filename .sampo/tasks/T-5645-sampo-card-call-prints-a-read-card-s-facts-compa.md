---
id: T-5645
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:31Z
batched_in: T-6812
---
# `sampo card call` prints a read card's facts compactly and takes several files in one…
## Raw request
> PERF: `sampo card call` prints a read card's facts compactly and takes several files in one call, so a card costs the lead less than reading the file or `sampo outline`
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: py-outline on plugin/lib/sampo/callcards.py (98,904 bytes) prints 28,176 bytes through `sampo card call` (callcards.py:1937, json.dumps indent=2) but 2,678 bytes through the existing `sampo outline`; text() caps only Smith's read at TEXT_CAP 8000 (callcards.py:60, :1440) and the Bash envelope plugin/hooks/compact (LIMIT 6000, on) cuts after the fact; cmd_card call takes one NAME and one inputs object (callcards.py:1845-1940), so no multi-file call; research/callcards/slice.md Part 1c: cards raised tokens on 5 of 7 repos.
> CONTEXT: tier M
> NEVER: change the `--json` result shape
> DONE-WHEN: the py-outline call on the 98 KB file prints at most 3,500 bytes by default, a tail line names `--full`, and `--full` restores today's output :: test $(sampo card call py-outline path=plugin/lib/sampo/callcards.py | wc -c) -le 3500
> DONE-WHEN: `sampo card call py-outline --each a.py b.py` runs the card once per file in one call and prints both under one `--max-chars` budget, while `--json` keeps today's shape :: python3 plugin/tests/run.py test_callcards -k each_files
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
- 2026-11-26T01:51:31Z batched into T-6812
## Follow-ups captured
