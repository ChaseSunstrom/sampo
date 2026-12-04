---
id: T-4213
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-11T08:32:37Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: aea100e1784cddf6
batched_in: T-6724
---
# Spar:c9654fca81f9 SessionStart: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Raw request
> spar:c9654fca81f9 SessionStart: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 55: invalid continuation byte
> 
> A hook crashed on mutant 5 of seed 616088332. Replay it in a sandboxed temp home:
>   sampo spar --seed 616088332 --replay 5
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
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
- 2026-11-11T08:32:37Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
