---
id: T-4793
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-16T08:32:04Z
updated: 2026-11-30T03:44:39Z
trigger: spar
trigger_key: 25397c2de77e6426
done_in: T-6753
---
# Spar:b769912d86cd SessionStart: json.decoder.JSONDecodeError: Expecting property name…
## Raw request
> spar:b769912d86cd SessionStart: json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 23 (char 22)
> 
> A hook crashed on mutant 1 of seed 1216584947. Replay it in a sandboxed temp home:
>   sampo spar --seed 1216584947 --replay 1
> 
> stderr tail:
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
> json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 23 (char 22)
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
- 2026-11-16T08:32:04Z created
- 2026-11-26T01:50:59Z batched into T-6753
- 2026-11-30T03:44:39Z done in T-6753 (batch)
## Follow-ups captured
