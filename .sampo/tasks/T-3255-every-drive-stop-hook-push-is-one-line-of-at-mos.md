---
id: T-3255
type: CLEAN
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T00:17:43Z
updated: 2026-12-03T17:27:34Z
---
# Every drive Stop-hook push is one line of at most 160 characters (recovery, lanes,…
## Raw request
> Every drive Stop-hook push is one line of at most 160 characters (recovery, lanes, drained, cost-cap, loop and background-work pushes run 200-450; T-3163 did the main one), and the SessionMode test uses the real labels (focus, memory paused)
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
- 2026-11-06T00:17:43Z created
- 2026-12-03T17:27:34Z dropped: done on trunk: every drive Stop push goes through hooks.py _line (cap DRIVE_LINE=160, hooks.py:29,10321: recovery, lane waits, drained, loop, cost-cap); test_hooks.py:6640 test_drive_feedback_is_one_short_line_naming_the_next_action; SessionMode test no longer exists
## Follow-ups captured
