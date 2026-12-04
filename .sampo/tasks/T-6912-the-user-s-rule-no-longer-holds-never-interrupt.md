---
id: T-6912
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T08:45:00Z
updated: 2026-11-30T20:38:49Z
asked: derived
done_in: T-8347
---
# The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
## Raw request
> [steer-check dccfa0a1@ee46bf982bdb] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit ee46bf982bdb it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-26T08:45:00Z created
- 2026-11-29T23:26:26Z batched into T-8347
- 2026-11-30T20:38:49Z done in T-8347 (batch)
## Follow-ups captured
