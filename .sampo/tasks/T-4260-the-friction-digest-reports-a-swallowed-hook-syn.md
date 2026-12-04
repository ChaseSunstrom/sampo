---
id: T-4260
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T11:59:45Z
updated: 2026-11-29T10:41:43Z
done_in: T-6716
---
# The friction digest reports a swallowed hook SyntaxError 14 times in 24 h without saying…
## Raw request
> FIX: the friction digest reports a swallowed hook SyntaxError 14 times in 24 h without saying whether it healed (plugin/hooks/hook:140-158 falls back to the committed library when the live copy is half-edited; fixes.py:96 parses fine now): at digest time (friction.py:236-246) re-compile each file a logged SyntaxError names and print healed or still broken; first red test in test_friction with a fake hooks.log line naming a valid file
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
- 2026-11-11T11:59:45Z created
- 2026-11-26T01:50:40Z batched into T-6716
- 2026-11-29T10:41:43Z done in T-6716 (batch)
## Follow-ups captured
