---
id: T-4454
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-12T08:32:35Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: 9d0383d72244d6ac
batched_in: T-6724
---
# Spar:3654d9fecc20 PreToolUse: AttributeError: 'NoneType' object has no attribute 'get'
## Raw request
> spar:3654d9fecc20 PreToolUse: AttributeError: 'NoneType' object has no attribute 'get'
> 
> A hook crashed on mutant 20 of seed 1862863035. Replay it in a sandboxed temp home:
>   sampo spar --seed 1862863035 --replay 20
> 
> stderr tail:
> ing handling of the above exception, another exception occurred:
> 
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 2488, in _pre_tool_use
>     ctx, p, act, found, block = _guard_decision(pl, guard)
>                                 ~~~~~~~~~~~~~~~^^^^^^^^^^^
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 2355, in _guard_decision
>     found = guard.findings(pl.get("tool_name", ""), pl.get("tool_input"), ctx)
>   File "HEAD:plugin/lib/fmguard.py", line 206, in findings
> AttributeError: 'NoneType' object has no attribute 'get'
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
- 2026-11-12T08:32:35Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
