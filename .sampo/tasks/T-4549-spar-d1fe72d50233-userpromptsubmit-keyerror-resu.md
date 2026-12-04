---
id: T-4549
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: spar
created: 2026-11-13T08:32:17Z
updated: 2026-11-30T02:38:56Z
trigger: spar
trigger_key: 83dd14e471fa05a9
done_in: T-6752
---
# Spar:d1fe72d50233 UserPromptSubmit: KeyError: 'resume_after_reload'
## Raw request
> spar:d1fe72d50233 UserPromptSubmit: KeyError: 'resume_after_reload'
> 
> A hook crashed on mutant 13 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 13
> 
> stderr tail:
> 2026-11-13T08:30:15Z UserPromptSubmit Traceback (most recent call last):
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 185, in _run
>     out = handler(payload) if handler else None
>           ~~~~~~~^^^^^^^^^
>   File "~/.claude/foreman/plugin/lib/sampo/hooks.py", line 1958, in user_prompt_submit
>     meta.pop("resume_after_reload")  # T-0145: the reloaded mod's prompt (or the user's) resumed it
>     ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
> KeyError: 'resume_after_reload'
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
- 2026-11-13T08:32:17Z created
- 2026-11-26T01:50:59Z batched into T-6752
- 2026-11-30T02:38:56Z done in T-6752 (batch)
## Follow-ups captured
