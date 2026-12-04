---
id: T-4973
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-18T08:32:28Z
updated: 2026-11-26T01:50:45Z
trigger: spar
trigger_key: 735a3789e14c44e0
batched_in: T-6726
---
# Spar:a873e59f5274 Stop: json.decoder.JSONDecodeError: Unterminated string starting at:…
## Raw request
> spar:a873e59f5274 Stop: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
> 
> A hook crashed on mutant 64 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 64
> 
> stderr tail:
> raw.strip() else {}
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
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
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
- 2026-11-18T08:32:28Z created
- 2026-11-26T01:50:45Z batched into T-6726
## Follow-ups captured
