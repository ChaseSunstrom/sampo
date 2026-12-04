---
id: T-4796
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-16T08:32:10Z
updated: 2026-11-30T05:13:13Z
trigger: spar
trigger_key: d108fcecf532412b
done_in: T-6757
---
# Spar:741dff076068 PreCompact: json.decoder.JSONDecodeError: Expecting ':' delimiter:…
## Raw request
> spar:741dff076068 PreCompact: json.decoder.JSONDecodeError: Expecting ':' delimiter: line 1 column 14 (char 13)
> 
> A hook crashed on mutant 43 of seed 1216584947. Replay it in a sandboxed temp home:
>   sampo spar --seed 1216584947 --replay 43
> 
> stderr tail:
> w) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Expecting ':' delimiter: line 1 column 14 (char 13)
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
- 2026-11-16T08:32:10Z created
- 2026-11-26T01:51:01Z batched into T-6757
- 2026-11-30T05:13:13Z done in T-6757 (batch)
## Follow-ups captured
