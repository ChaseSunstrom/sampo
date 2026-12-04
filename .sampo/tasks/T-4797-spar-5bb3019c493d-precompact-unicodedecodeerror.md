---
id: T-4797
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-16T08:32:11Z
updated: 2026-11-30T01:43:28Z
trigger: spar
trigger_key: d56067e0940a66ce
done_in: T-6758
---
# Spar:5bb3019c493d PreCompact: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Raw request
> spar:5bb3019c493d PreCompact: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
> 
> A hook crashed on mutant 47 of seed 1216584947. Replay it in a sandboxed temp home:
>   sampo spar --seed 1216584947 --replay 47
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 53: invalid continuation byte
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
- 2026-11-16T08:32:11Z created
- 2026-11-26T01:51:02Z batched into T-6758
- 2026-11-30T01:43:28Z done in T-6758 (batch)
## Follow-ups captured
