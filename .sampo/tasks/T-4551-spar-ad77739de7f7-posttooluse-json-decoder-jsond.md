---
id: T-4551
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-13T08:32:20Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: dd6640402b15961b
done_in: T-6727
---
# Spar:ad77739de7f7 PostToolUse: json.decoder.JSONDecodeError: Extra data: line 1 column…
## Raw request
> spar:ad77739de7f7 PostToolUse: json.decoder.JSONDecodeError: Extra data: line 1 column 122 (char 121)
> 
> A hook crashed on mutant 23 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 23
> 
> stderr tail:
> 2026-11-13T08:30:15Z PostToolUse Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 181, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 122 (char 121)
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
- 2026-11-13T08:32:20Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
