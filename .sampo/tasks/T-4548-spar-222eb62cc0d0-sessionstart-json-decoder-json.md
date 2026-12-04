---
id: T-4548
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-13T08:32:14Z
updated: 2026-11-30T05:13:13Z
trigger: spar
trigger_key: 3f0bcf4f8f368de5
done_in: T-6757
---
# Spar:222eb62cc0d0 SessionStart: json.decoder.JSONDecodeError: Expecting ',' delimiter:…
## Raw request
> spar:222eb62cc0d0 SessionStart: json.decoder.JSONDecodeError: Expecting ',' delimiter: line 1 column 22 (char 21)
> 
> A hook crashed on mutant 1 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 1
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
> json.decoder.JSONDecodeError: Expecting ',' delimiter: line 1 column 22 (char 21)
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
- 2026-11-13T08:32:14Z created
- 2026-11-26T01:51:01Z batched into T-6757
- 2026-11-30T05:13:13Z done in T-6757 (batch)
## Follow-ups captured
