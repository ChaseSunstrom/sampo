---
id: T-4696
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-15T08:32:40Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: 685ef9ae0b1b3733
done_in: T-6727
---
# Spar:3f91860d807a PostToolUseFailure: json.decoder.JSONDecodeError: Extra data: line 1…
## Raw request
> spar:3f91860d807a PostToolUseFailure: json.decoder.JSONDecodeError: Extra data: line 1 column 99 (char 98)
> 
> A hook crashed on mutant 37 of seed 881083702. Replay it in a sandboxed temp home:
>   sampo spar --seed 881083702 --replay 37
> 
> stderr tail:
> 2026-11-15T08:30:30Z PostToolUseFailure Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 185, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 99 (char 98)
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
- 2026-11-15T08:32:40Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
