---
id: T-5351
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-19T08:32:19Z
updated: 2026-11-30T01:43:28Z
trigger: spar
trigger_key: aca9ccfbb2388426
done_in: T-6758
---
# Spar:5b78353f2599 SubagentStart: UnicodeDecodeError: 'utf-8' codec can't decode byte…
## Raw request
> spar:5b78353f2599 SubagentStart: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 62: invalid continuation byte
> 
> A hook crashed on mutant 82 of seed 1693981274. Replay it in a sandboxed temp home:
>   sampo spar --seed 1693981274 --replay 82
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 176, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 62: invalid continuation byte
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
- 2026-11-19T08:32:19Z created
- 2026-11-26T01:51:02Z batched into T-6758
- 2026-11-30T01:43:28Z done in T-6758 (batch)
## Follow-ups captured
