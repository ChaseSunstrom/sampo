---
id: T-4453
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-12T08:32:34Z
updated: 2026-11-26T01:50:44Z
trigger: spar
trigger_key: d47b23bcdd1a6223
batched_in: T-6724
---
# Spar:d5e1097cfcdc PreToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed…
## Raw request
> spar:d5e1097cfcdc PreToolUse: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 97: invalid continuation byte
> 
> A hook crashed on mutant 19 of seed 1862863035. Replay it in a sandboxed temp home:
>   sampo spar --seed 1862863035 --replay 19
> 
> stderr tail:
> Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/hooks/hook", line 159, in <module>
>     _data = STDIN.decode("utf-8", "replace") if STDIN is not None else sys.stdin.read()
>                                                                        ~~~~~~~~~~~~~~^^
>   File "<frozen codecs>", line 325, in decode
> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xed in position 97: invalid continuation byte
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
- 2026-11-12T08:32:34Z created
- 2026-11-26T01:50:44Z batched into T-6724
## Follow-ups captured
