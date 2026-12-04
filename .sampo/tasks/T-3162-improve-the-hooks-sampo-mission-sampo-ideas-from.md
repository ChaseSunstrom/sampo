---
id: T-3162
type: RESEARCH
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: self
created: 2026-11-05T06:13:46Z
updated: 2026-11-27T02:12:45Z
friction_at: 2026-11-06T21:55:51Z
batched_in: T-6616
---
# Improve the hooks: sampo mission + sampo ideas from the user's friction
## Raw request
> how come the "ran 3 stop hooks" message in the CC terminal here isn't being rendered like the rest of the mod text in your output, and a few other things arent either
> (the user's friction with the hooks: run fm mission --request on it, then sampo ideas, then a build round)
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
- 2026-11-05T06:13:46Z created
- 2026-11-26T01:49:37Z batched into T-6616
- 2026-11-27T02:12:45Z finding: the 'Ran N stop hooks' line is Claude Code's own summary. Plugin registers 2 Stop hooks (hooks/hook, hooks/wait-timer) and the user's ~/.claude/settings.json adds a 3rd (shepherd-on-stop.sh). Sampo's mod text arrives as systemMessage (hooks.py ~1216, ~7718-7904), drawn by CC's own renderer, so the count line cannot take the mod's style from Sampo.
## Follow-ups captured
