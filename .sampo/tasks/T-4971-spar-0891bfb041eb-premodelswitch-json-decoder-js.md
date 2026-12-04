---
id: T-4971
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-18T08:32:26Z
updated: 2026-11-30T01:36:22Z
trigger: spar
trigger_key: a5c7da04786f5b0c
done_in: T-6727
---
# Spar:0891bfb041eb PreModelSwitch: json.decoder.JSONDecodeError: Extra data: line 1…
## Raw request
> spar:0891bfb041eb PreModelSwitch: json.decoder.JSONDecodeError: Extra data: line 1 column 89 (char 88)
> 
> A hook crashed on mutant 58 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 58
> 
> stderr tail:
> 2026-11-18T08:30:14Z PreModelSwitch Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 186, in _run
>     payload = json.loads(raw) if raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 348, in decode
>     raise JSONDecodeError("Extra data", s, end)
> json.decoder.JSONDecodeError: Extra data: line 1 column 89 (char 88)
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
- 2026-11-18T08:32:26Z created
- 2026-11-26T01:50:46Z batched into T-6727
- 2026-11-30T01:36:22Z done in T-6727 (batch)
## Follow-ups captured
