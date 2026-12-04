---
id: T-4552
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-13T08:32:21Z
updated: 2026-11-30T01:43:28Z
trigger: spar
trigger_key: 8579dbb8cce743d0
done_in: T-6758
---
# Spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Raw request
> spar:153836127649 PostToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 133: invalid continuation byte
> 
> A hook crashed on mutant 26 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 26
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 133: invalid continuation byte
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
- 2026-11-13T08:32:21Z created
- 2026-11-26T01:51:02Z batched into T-6758
- 2026-11-30T01:43:28Z done in T-6758 (batch)
## Follow-ups captured
