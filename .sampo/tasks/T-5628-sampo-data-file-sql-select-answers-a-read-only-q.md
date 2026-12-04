---
id: T-5628
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-29T17:02:20Z
done_in: T-6815
---
# `sampo data FILE --sql "<select>"` answers a read-only query on a csv, jsonl or sqlite…
## Raw request
> FEATURE: `sampo data FILE --sql "<select>"` answers a read-only query on a csv, jsonl or sqlite file in one capped call
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: instr.py:550 cmd_data shows schema, stats and 5 rows only; dataproof.py:60 _open already opens sqlite read-only or a csv in memory with a SELECT-only authorizer and a deadline, used by `sampo prove --data` alone (canary cmd_data, _open found); duckdb is not installed. Lead effect: replaces a python3 sqlite3 heredoc or several head/awk calls, and the iterations to get the query right, with one call of at most 40 rows.
> NEVER: run any statement the authorizer denies (INSERT, ATTACH, PRAGMA writes, load_extension)
> DONE-WHEN: `sampo data x.csv --sql "select count(*) from x"` prints the count, and `--sql "drop table x"` is refused with the authorizer's message and leaves the file unchanged :: python3 plugin/tests/run.py test_instruments -k sql
> DONE-WHEN: output is cut at 40 rows with "(N more rows)" :: python3 plugin/tests/run.py test_instruments -k sql_cap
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
- 2026-11-26T01:51:33Z batched into T-6815
- 2026-11-29T17:02:20Z done in T-6815 (batch)
## Follow-ups captured
