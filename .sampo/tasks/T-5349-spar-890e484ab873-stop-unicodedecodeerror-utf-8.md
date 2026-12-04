---
id: T-5349
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-19T08:32:17Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: fcb0157a87447a33
batched_in: T-6724
---
# Spar:890e484ab873 Stop: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in…
## Raw request
> spar:890e484ab873 Stop: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 61: invalid continuation byte
> 
> A hook crashed on mutant 68 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 68
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 61: invalid continuation byte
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
- 2026-11-19T08:32:17Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
