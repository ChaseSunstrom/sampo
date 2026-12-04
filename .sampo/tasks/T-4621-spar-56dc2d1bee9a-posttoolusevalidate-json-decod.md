---
id: T-4621
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-14T08:32:18Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: 58e1ddf4adfaaf45
done_in: T-6727
---
# Spar:56dc2d1bee9a PostToolUseValidate: json.decoder.JSONDecodeError: Extra data: line 1…
## Raw request
> spar:56dc2d1bee9a PostToolUseValidate: json.decoder.JSONDecodeError: Extra data: line 1 column 86 (char 85)
> 
> A hook crashed on mutant 30 of seed 1418114555. Replay it in a sandboxed temp home:
>   sampo spar --seed 1418114555 --replay 30
> 
> stderr tail:
> 2026-11-14T08:30:09Z PostToolUseValidate Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 183, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 86 (char 85)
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
- 2026-11-14T08:32:18Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
