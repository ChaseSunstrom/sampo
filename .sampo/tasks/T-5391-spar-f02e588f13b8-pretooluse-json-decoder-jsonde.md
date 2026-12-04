---
id: T-5391
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-20T08:32:12Z
updated: 2026-11-30T03:44:39Z
trigger: spar
trigger_key: e179efd3cf385ee9
done_in: T-6753
---
# Spar:f02e588f13b8 PreToolUse: json.decoder.JSONDecodeError: Expecting property name…
## Raw request
> spar:f02e588f13b8 PreToolUse: json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 24 (char 23)
> 
> A hook crashed on mutant 15 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 15
> 
> stderr tail:
> _use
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
> json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 24 (char 23)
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
- 2026-11-20T08:32:12Z created
- 2026-11-26T01:50:59Z batched into T-6753
- 2026-11-30T03:44:39Z done in T-6753 (batch)
## Follow-ups captured
