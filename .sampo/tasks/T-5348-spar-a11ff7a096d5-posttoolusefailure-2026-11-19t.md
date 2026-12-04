---
id: T-5348
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-19T08:32:14Z
updated: 2026-11-30T03:44:39Z
trigger: spar
trigger_key: 3cbe223e7d700b0a
done_in: T-6753
---
# Spar:a11ff7a096d5 PostToolUseFailure: 2026-11-19T08:30:10Z PostToolUseFailure malformed…
## Raw request
> spar:a11ff7a096d5 PostToolUseFailure: 2026-11-19T08:30:10Z PostToolUseFailure malformed hook input (not a JSON object); ignored
> 
> A hook crashed on mutant 36 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 36
> 
> stderr tail:
> py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 37 (char 36)
> 2026-11-19T08:30:10Z PostToolUseFailure malformed hook input (not a JSON object); ignored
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
- 2026-11-19T08:32:14Z created
- 2026-11-26T01:50:59Z batched into T-6753
- 2026-11-30T03:44:39Z done in T-6753 (batch)
## Follow-ups captured
