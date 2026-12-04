---
id: T-4452
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-12T08:32:33Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: 87d84929b825a285
batched_in: T-6724
---
# Spar:16ca81e472ca PreToolUse: json.decoder.JSONDecodeError: Extra data: line 1 column 86…
## Raw request
> spar:16ca81e472ca PreToolUse: json.decoder.JSONDecodeError: Extra data: line 1 column 86 (char 85)
> 
> A hook crashed on mutant 16 of seed 1862863035. Replay it in a sandboxed temp home:
>   sampo spar --seed 1862863035 --replay 16
> 
> stderr tail:
> ll-a28qrfiu/home/state/logs/hooks.log. If this persists: claude plugin disable sampo@sampo
> 2026-11-12T08:30:29Z PreToolUse Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 2424, in _pre_tool_use
>     pl = json.loads(raw)
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 86 (char 85)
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
- 2026-11-12T08:32:33Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
