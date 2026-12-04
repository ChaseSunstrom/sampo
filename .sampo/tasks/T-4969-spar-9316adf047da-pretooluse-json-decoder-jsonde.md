---
id: T-4969
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-18T08:32:16Z
updated: 2026-11-30T03:44:39Z
trigger: spar
trigger_key: a7f41652e117f542
done_in: T-6753
---
# Spar:9316adf047da PreToolUse: json.decoder.JSONDecodeError: Expecting value: line 1…
## Raw request
> spar:9316adf047da PreToolUse: json.decoder.JSONDecodeError: Expecting value: line 1 column 36 (char 35)
> 
> A hook crashed on mutant 15 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 15
> 
> stderr tail:
> /sampo/hooks.py", line 2731, in _pre_tool_use
>     pl = json.loads(raw)
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 363, in raw_decode
>     raise JSONDecodeError("Expecting value", s, err.value) from None
> json.decoder.JSONDecodeError: Expecting value: line 1 column 36 (char 35)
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
- 2026-11-18T08:32:16Z created
- 2026-11-18T09:30:02Z lane: ~/.claude/foreman.lanes/T-4969 on foreman/T-4969
- 2026-11-18T09:30:11Z lane removed: ~/.claude/foreman.lanes/T-4969
- 2026-11-26T01:50:59Z batched into T-6753
- 2026-11-30T03:44:39Z done in T-6753 (batch)
## Follow-ups captured
