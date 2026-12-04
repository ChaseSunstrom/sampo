---
id: T-4794
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-16T08:32:06Z
updated: 2026-11-30T03:44:39Z
trigger: spar
trigger_key: f6ae67eff9d1b1be
done_in: T-6753
---
# Spar:9c56a37429be PreToolUse: json.decoder.JSONDecodeError: Expecting ':' delimiter:…
## Raw request
> spar:9c56a37429be PreToolUse: json.decoder.JSONDecodeError: Expecting ':' delimiter: line 1 column 57 (char 56)
> 
> A hook crashed on mutant 15 of seed 1216584947. Replay it in a sandboxed temp home:
>   sampo spar --seed 1216584947 --replay 15
> 
> stderr tail:
> ", line 2602, in _pre_tool_use
>     pl = json.loads(raw)
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Expecting ':' delimiter: line 1 column 57 (char 56)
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
- 2026-11-16T08:32:06Z created
- 2026-11-26T01:50:59Z batched into T-6753
- 2026-11-30T03:44:39Z done in T-6753 (batch)
## Follow-ups captured
