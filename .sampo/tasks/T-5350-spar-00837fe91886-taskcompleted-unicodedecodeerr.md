---
id: T-5350
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-19T08:32:18Z
updated: 2026-11-30T01:43:28Z
trigger: spar
trigger_key: f8bf1a569a71b6b3
done_in: T-6758
---
# Spar:00837fe91886 TaskCompleted: UnicodeDecodeError: 'utf-8' codec can't decode byte…
## Raw request
> spar:00837fe91886 TaskCompleted: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 55: invalid continuation byte
> 
> A hook crashed on mutant 75 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 75
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 55: invalid continuation byte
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
- 2026-11-19T08:32:18Z created
- 2026-11-26T01:51:02Z batched into T-6758
- 2026-11-30T01:43:28Z done in T-6758 (batch)
## Follow-ups captured
