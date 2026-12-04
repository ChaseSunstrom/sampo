---
id: T-4699
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-15T08:32:45Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: 496d5c15f62e3549
done_in: T-6727
---
# Spar:4f07a797d31d PreCompact: json.decoder.JSONDecodeError: Extra data: line 1 column 42…
## Raw request
> spar:4f07a797d31d PreCompact: json.decoder.JSONDecodeError: Extra data: line 1 column 42 (char 41)
> 
> A hook crashed on mutant 44 of seed 881083702. Replay it in a sandboxed temp home:
>   sampo spar --seed 881083702 --replay 44
> 
> stderr tail:
> 2026-11-15T08:30:30Z PreCompact Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 185, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 42 (char 41)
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
- 2026-11-15T08:32:45Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
