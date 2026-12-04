---
id: T-4215
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-11T08:32:39Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: 3a3d69b6f6fcb232
done_in: T-6727
---
# Spar:003117c7148e UserPromptSubmit: json.decoder.JSONDecodeError: Extra data: line 1…
## Raw request
> spar:003117c7148e UserPromptSubmit: json.decoder.JSONDecodeError: Extra data: line 1 column 50 (char 49)
> 
> A hook crashed on mutant 9 of seed 616088332. Replay it in a sandboxed temp home:
>   sampo spar --seed 616088332 --replay 9
> 
> stderr tail:
> 2026-11-11T08:30:35Z UserPromptSubmit Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 180, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 50 (char 49)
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
- 2026-11-11T08:32:39Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
