---
id: T-4620
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-14T08:32:17Z
updated: 2026-11-26T01:50:45Z
trigger: spar
trigger_key: 8ff003a88ea24963
batched_in: T-6726
---
# Spar:9ae839c770f4 PostToolUseValidate: json.decoder.JSONDecodeError: Unterminated string…
## Raw request
> spar:9ae839c770f4 PostToolUseValidate: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 73 (char 72)
> 
> A hook crashed on mutant 29 of seed 1418114555. Replay it in a sandboxed temp home:
>   sampo spar --seed 1418114555 --replay 29
> 
> stderr tail:
> w.strip() else {}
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
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 73 (char 72)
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
- 2026-11-14T08:32:17Z created
- 2026-11-26T01:50:45Z batched into T-6726
## Follow-ups captured
