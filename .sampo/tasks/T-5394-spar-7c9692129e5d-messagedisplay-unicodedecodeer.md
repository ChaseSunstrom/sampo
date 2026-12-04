---
id: T-5394
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-20T08:32:21Z
updated: 2026-11-30T02:38:56Z
trigger: spar
trigger_key: a43af8cb36e157ff
done_in: T-6752
---
# Spar:7c9692129e5d MessageDisplay: UnicodeDecodeError: 'utf-8' codec can't decode byte…
## Raw request
> spar:7c9692129e5d MessageDisplay: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 54: invalid continuation byte
> 
> A hook crashed on mutant 103 of seed 360864088. Replay it in a sandboxed temp home:
>   sampo spar --seed 360864088 --replay 103
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 54: invalid continuation byte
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
- 2026-11-20T08:32:21Z created
- 2026-11-26T01:50:59Z batched into T-6752
- 2026-11-30T02:38:56Z done in T-6752 (batch)
## Follow-ups captured
