---
id: T-5659
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/jobsreg.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# `sampo jobs wait ID|NAME [--max S]` waits for a registered background job and prints…
## Raw request
> FEATURE: `sampo jobs wait ID|NAME [--max S]` waits for a registered background job and prints elapsed against typical plus the last log lines, in one call @plugin/lib/sampo/jobsreg.py
> CONTEXT: (C53, saving 4) sampo repeats --sequences --days 14 lists four pgrep or nice then `timeout N tail --pid` chains (66x, 66x, 63x, 37x: 232 runs, 501 calls saved by its own count); sampo jobs has only ls, add, end (jobsreg.py:177) and plugin/macros holds one routine (sweep-lanes.json, macros.py:1), so each by-hand wait stays a three-call chain. Tier hint: S.
> DONE-WHEN: a job added with --pid and --log is waited on in one call that returns when the pid exits, or at --max naming the elapsed time, with the last 10 log lines :: python3 plugin/tests/run.py test_jobsreg -k wait
> DONE-WHEN: the verb's help lists wait :: sampo jobs --help | grep -q wait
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6818
## Follow-ups captured
