---
id: T-5418
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-21T08:32:12Z
updated: 2026-11-30T02:38:56Z
trigger: spar
trigger_key: 156e5ac9034c789f
done_in: T-6752
---
# Spar:68dd279b6cd2 PermissionRequest: UnicodeDecodeError: 'utf-8' codec can't decode byte…
## Raw request
> spar:68dd279b6cd2 PermissionRequest: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 88: invalid continuation byte
> 
> A hook crashed on mutant 124 of seed 239166533. Replay it in a sandboxed temp home:
>   sampo spar --seed 239166533 --replay 124
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 88: invalid continuation byte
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
- 2026-11-21T08:32:12Z created
- 2026-11-26T01:50:59Z batched into T-6752
- 2026-11-30T02:38:56Z done in T-6752 (batch)
## Follow-ups captured
