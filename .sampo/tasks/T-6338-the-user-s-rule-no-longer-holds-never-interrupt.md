---
id: T-6338
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:55:33Z
updated: 2026-11-26T01:51:08Z
asked: derived
batched_in: T-6769
---
# The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
## Raw request
> [steer-check dccfa0a1@44c6b73cd00f] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit 44c6b73cd00f it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-25T08:55:33Z created
- 2026-11-26T01:51:08Z batched into T-6769
## Follow-ups captured
