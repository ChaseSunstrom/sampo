---
id: T-4695
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-15T08:32:30Z
updated: 2026-11-30T05:13:13Z
trigger: spar
trigger_key: c9b52f6d21ea93fa
done_in: T-6757
---
# Spar:8891aa4fb186 UserPromptSubmit: json.decoder.JSONDecodeError: Expecting value: line…
## Raw request
> spar:8891aa4fb186 UserPromptSubmit: json.decoder.JSONDecodeError: Expecting value: line 1 column 33 (char 32)
> 
> A hook crashed on mutant 8 of seed 881083702. Replay it in a sandboxed temp home:
>   sampo spar --seed 881083702 --replay 8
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
> json.decoder.JSONDecodeError: Expecting value: line 1 column 33 (char 32)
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
- 2026-11-15T08:32:30Z created
- 2026-11-26T01:51:01Z batched into T-6757
- 2026-11-30T05:13:13Z done in T-6757 (batch)
## Follow-ups captured
