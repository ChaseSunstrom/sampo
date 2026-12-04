---
id: T-7080
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T02:14:28Z
updated: 2026-12-03T05:48:14Z
asked: verbatim
---
# Fold Sampo's two Stop hooks (hooks/hook, hooks/wait-timer) into one dispatcher only if…
## Raw request
> FIX: fold Sampo's two Stop hooks (hooks/hook, hooks/wait-timer) into one dispatcher only if the asyncRewake wait-timer can keep its behaviour; measure the Ran-N count before and after (T-3162, T-4692 idea).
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
- 2026-11-27T02:14:28Z created
- 2026-12-03T05:48:14Z night pass: not foldable. A hook handler is either sync (Stop hook, 30 s, can block) or asyncRewake (wait-timer, 7500 s sleep, exit 2 wakes); one dispatcher would either block Stop for hours or lose blocking (plugins.py:147-148). Decision 2026-12-01 keeps both. Ran-N count line is Claude Code's own (T-3162). Close as answered.
## Follow-ups captured
