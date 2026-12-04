---
id: T-4916
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-17T18:21:15Z
updated: 2026-12-03T17:54:57Z
carried_from: T-4811
carried_line: no copy of the other project's script into this repo or its tests (the fixture is synthetic, same shapes); no change to which commands are dangerous; no edit of the other project's script to dodge the read (the kith session did not edit the guard, and this fix must not need it to); repeated constructs that already read fast (pipes, substitutions, functions, nested ifs and calls) only need to stay fast. kith task t-0640 waits on this; unblocking it is that session's step once this ships (no criterion here can run its tests).
---
# Left out of T-4811: No copy of the other project's script into this repo or its tests…
## Raw request
> Left out of T-4811 (Ward's script read is superlinear in a long shell script's prefix, and misreads a trap's…): No copy of the other project's script into this repo or its tests (the fixture is synthetic, same shapes); no change to which commands are dangerous; no edit of the other project's script to dodge the read (the kith session did not edit the guard, and this fix must not need it to); repeated constructs that already read fast (pipes, substitutions, functions, nested ifs and calls) only need to stay fast. kith task T-0640 waits on this; unblocking it is that session's step once this ships (no criterion here can run its tests).
> 
> The request asked for this: "kith task T-0640 waits on this;"
> The plan put it under Non-goals, so T-4811 closed without it. Build it, or drop it on purpose.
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
- 2026-11-17T18:21:15Z created
- 2026-12-03T17:54:57Z dropped: done on trunk: T-4811 landed (fc21958fc6, 918e76eedc) with a synthetic fixture (plugin/tests/test_guard_script_scale.py docstring: shapes of a long CI script, none of its text), no copy of the other project's script, no change to which commands are dangerous, no edit of the other script; every non-goal was honored
## Follow-ups captured
