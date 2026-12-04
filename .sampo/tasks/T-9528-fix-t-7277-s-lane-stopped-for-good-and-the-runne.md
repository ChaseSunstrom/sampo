---
id: T-9528
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:45Z
updated: 2026-12-03T17:40:16Z
asked: derived
trigger: lane-stuck
trigger_key: 8216ca332f400dc5
inferred_deps: [T-7277]
inferred_why: T-7277: named in its request
---
# FIX: T-7277's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-7277's lane stopped for good, and the runner won't resume it
> lane stuck: T-7277
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a8ac414757f610849 at b09e625b2c0f holds its work. Its last reasons: - 2026-11-27T09:34:26Z blocked: finish refused: 7 test_hooks classes fail (SessionStart lead rooms, Stop lead holds); none of hooks.py/test_hooks.py is in the 3 changed files, and the failures reproduce with FOREMAN_* env unset. Likely the stale base_tree (T-7278) pulling trunk hook changes into the linked-test set; not verified on trunk (guard blocks running Sampo tests outside the lane). Fix ne…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-7277: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:45Z created
- 2026-12-03T17:40:16Z dropped: stale: T-7277 is planned again (2026-12-03T15:00Z), not blocked; the runner owns it
## Follow-ups captured
