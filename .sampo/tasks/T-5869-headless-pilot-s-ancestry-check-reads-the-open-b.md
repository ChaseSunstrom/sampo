---
id: T-5869
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5860]
source: user
created: 2026-11-22T15:29:03Z
updated: 2026-11-26T01:51:24Z
asked: derived
batched_in: T-6800
---
# headless_pilot's ancestry check reads the open-brief index (or a small pilot pid file), not load_briefs over 3,530 briefs on every PreToolUse of a lead or non-builder session in a lane (T-5860 review: the cost active_brief_fast exists to avoid)
## Raw request
> headless_pilot's ancestry check reads the open-brief index (or a small pilot pid file), not load_briefs over 3,530 briefs on every PreToolUse of a lead or non-builder session in a lane (T-5860 review: the cost active_brief_fast exists to avoid)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] headless_pilot() without the marker reads no full brief list: a test counts load_briefs calls (0) and still matches a recorded claude pid — verify with `python3 plugin/tests/run.py test_pilotsig -k AncestryCheap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test counting load_briefs; read BRIEF_OPEN index meta (claude_pid, claude_start) or a pilot-owned pid file in state  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T15:29:03Z created
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
