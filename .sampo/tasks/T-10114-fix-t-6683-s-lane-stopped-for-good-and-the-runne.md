---
id: T-10114
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:09:45Z
updated: 2026-12-03T17:50:04Z
asked: derived
trigger: lane-stuck
trigger_key: b3916812824ed0cc
inferred_deps: [T-6683]
inferred_why: T-6683: named in its request
---
# FIX: T-6683's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6683's lane stopped for good, and the runner won't resume it
> lane stuck: T-6683
> CONTEXT: lane ~/.claude/foreman.lanes/T-6683 at 411e87d4ae73 holds its work. Its last reasons: - 2026-12-02T16:47:24Z blocked: T-3912 unmet: its narrowing criterion needs a reproducer that is not on trunk (mkdir/git shapes pass; only recorded S/prev refusal is IFS text inside a nested python3 -I -c body). T-3743 done: regression pin IfsPrefixOnRead in test_guard_overrefusal.py, 109 + 34 pass. Uncommitted in lane. test_guard_diff -k names in the criteria do not exist.
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6683: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:09:45Z created
- 2026-12-03T17:50:04Z dropped: stale: T-6683 is dropped, so its lane needs no recovery
## Follow-ups captured
