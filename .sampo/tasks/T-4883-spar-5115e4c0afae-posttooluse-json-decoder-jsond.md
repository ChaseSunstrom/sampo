---
id: T-4883
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-17T08:32:08Z
updated: 2026-11-30T05:13:13Z
trigger: spar
trigger_key: 8a435a78c81ed7eb
done_in: T-6757
---
# Spar:5115e4c0afae PostToolUse: json.decoder.JSONDecodeError: Expecting value: line 1…
## Raw request
> spar:5115e4c0afae PostToolUse: json.decoder.JSONDecodeError: Expecting value: line 1 column 73 (char 72)
> 
> A hook crashed on mutant 22 of seed 1161101248. Replay it in a sandboxed temp home:
>   sampo spar --seed 1161101248 --replay 22
> 
> stderr tail:
> = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 363, in raw_decode
>     raise JSONDecodeError("Expecting value", s, err.value) from None
> json.decoder.JSONDecodeError: Expecting value: line 1 column 73 (char 72)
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
- 2026-11-17T08:32:08Z created
- 2026-11-26T01:51:01Z batched into T-6757
- 2026-11-30T05:13:13Z done in T-6757 (batch)
## Follow-ups captured
