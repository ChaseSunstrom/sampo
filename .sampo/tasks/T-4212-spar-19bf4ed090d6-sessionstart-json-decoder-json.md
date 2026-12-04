---
id: T-4212
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-11T08:32:36Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: 948a63e8ca10513e
done_in: T-6727
---
# Spar:19bf4ed090d6 SessionStart: json.decoder.JSONDecodeError: Extra data: line 1 column…
## Raw request
> spar:19bf4ed090d6 SessionStart: json.decoder.JSONDecodeError: Extra data: line 1 column 44 (char 43)
> 
> A hook crashed on mutant 2 of seed 616088332. Replay it in a sandboxed temp home:
>   sampo spar --seed 616088332 --replay 2
> 
> stderr tail:
> 2026-11-11T08:30:35Z SessionStart Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 180, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 44 (char 43)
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
- 2026-11-11T08:32:36Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
