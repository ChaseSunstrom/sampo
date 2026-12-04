---
id: T-7205
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T06:49:53Z
updated: 2026-12-01T04:16:52Z
asked: derived
done_in: T-8400
---
# T-4240 audit leads, no reproducer yet: (1) test_guard_option_inventory.py ~238-244…
## Raw request
> T-4240 audit leads, no reproducer yet: (1) test_guard_option_inventory.py ~238-244 returns EMPTY for an unknown method call, so subprocess.run([args.x.resolve()]) may miss x; (2) ~298-301 drops labels that have an attribute, so a constructed object's .cmd may miss x
> (a follow-up captured on T-4240)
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
- 2026-11-27T06:49:53Z created
- 2026-11-29T23:27:31Z batched into T-8400
- 2026-12-01T04:16:52Z done in T-8400 (batch)
## Follow-ups captured
