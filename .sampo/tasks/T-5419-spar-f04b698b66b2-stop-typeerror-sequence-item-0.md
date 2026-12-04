---
id: T-5419
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-21T08:32:14Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: 0e4ca66e1a0b73da
batched_in: T-6724
---
# Spar:f04b698b66b2 Stop: TypeError: sequence item 0: expected str instance, NoneType found
## Raw request
> spar:f04b698b66b2 Stop: TypeError: sequence item 0: expected str instance, NoneType found
> 
> A hook crashed on mutant 699 of seed 239166533. Replay it in a sandboxed temp home:
>   sampo spar --seed 239166533 --replay 699
> 
> stderr tail:
> eman/plugin/lib/sampo/hooks.py", line 6439, in _drive
>     reason = _drive_push(p, sd, briefs, pl, g, saved)
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 6719, in _drive_push
>     jm = [f". Waiting on {c.joinmore(running, 3)}", f". Waiting on {c.joinmore(running, 1)}"]
>                           ~~~~~~~~~~^^^^^^^^^^^^
>   File "~/.claude/foreman/plugin/lib/sampo/core.py", line 183, in joinmore
>     return sep.join(shown + ([note] if note else []))
>            ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
> TypeError: sequence item 0: expected str instance, NoneType found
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
- 2026-11-21T08:32:14Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
