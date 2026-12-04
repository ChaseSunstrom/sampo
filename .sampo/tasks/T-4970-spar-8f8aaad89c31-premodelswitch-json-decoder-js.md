---
id: T-4970
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-18T08:32:25Z
updated: 2026-11-26T01:50:45Z
trigger: spar
trigger_key: 3001d76476605618
batched_in: T-6726
---
# Spar:8f8aaad89c31 PreModelSwitch: json.decoder.JSONDecodeError: Unterminated string…
## Raw request
> spar:8f8aaad89c31 PreModelSwitch: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> 
> A hook crashed on mutant 57 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 57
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
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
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
- 2026-11-18T08:32:25Z created
- 2026-11-26T01:50:45Z batched into T-6726
## Follow-ups captured
