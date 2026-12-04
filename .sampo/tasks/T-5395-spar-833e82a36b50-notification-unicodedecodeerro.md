---
id: T-5395
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-20T08:32:22Z
updated: 2026-11-30T01:43:29Z
trigger: spar
trigger_key: 56ed5cf02e2d0bfa
done_in: T-6758
---
# Spar:833e82a36b50 Notification: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Raw request
> spar:833e82a36b50 Notification: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 56: invalid continuation byte
> 
> A hook crashed on mutant 110 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 110
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 56: invalid continuation byte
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
- 2026-11-20T08:32:22Z created
- 2026-11-26T01:51:02Z batched into T-6758
- 2026-11-30T01:43:29Z done in T-6758 (batch)
## Follow-ups captured
