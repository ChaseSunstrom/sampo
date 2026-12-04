---
id: T-5647
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-29T18:10:56Z
done_in: T-6689
---
# A Ward denial costs the lead one sentence and one next step, and `--help` on a guarded…
## Raw request
> FIX: A Ward denial costs the lead one sentence and one next step, and `--help` on a guarded verb is not denied
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo guard try "sampo serve --help"` answers deny remote today (fmguard.py:8669: _fm_subcommand skips the flag, returns None, and None is not in status or stop); `sampo guard mine --days 7` here: 89 refusals, median message 504 chars, 81 over 400, 45,168 chars in all, 9 of 89 allowed today; messages are built at fmguard.py:440-485 (the core one is about 640 chars with three paths); the long form already exists as `sampo explain block` (recall.py:1415 render_explain) beside guard try, wrong and mine.
> CONTEXT: tier M
> NEVER: shorten a message by dropping the category or how it is granted
> DONE-WHEN: `--help` or -h on a guarded verb is allowed while `sampo serve` itself is still denied :: sampo guard try "sampo serve --help" | grep -q "^allow"
> DONE-WHEN: every Ward category's denial text for its test case is at most 320 chars, keeps the category name and how it is granted, and `sampo explain block` still prints the full reason :: python3 plugin/tests/run.py test_guard_cases -k denial_brief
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
- 2026-11-26T01:50:27Z batched into T-6689
- 2026-11-29T18:10:56Z done in T-6689 (batch)
## Follow-ups captured
