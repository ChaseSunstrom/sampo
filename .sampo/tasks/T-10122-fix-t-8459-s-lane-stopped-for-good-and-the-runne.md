---
id: T-10122
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:11:36Z
updated: 2026-12-03T17:47:56Z
asked: derived
trigger: lane-stuck
trigger_key: a03597f5f9648d4c
inferred_deps: [T-7665, T-8232, T-8459]
inferred_why: T-7665: named in its request; T-8232: named in its request; T-8459: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8459's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8459's lane stopped for good, and the runner won't resume it
> lane stuck: T-8459
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a6d493bd837ce62ed at a7262baf8f13 holds its work. Its last reasons: - 2026-12-02T10:13:40Z blocked: Not finishable yet. Criteria 2, 3, 4, 5, 8 pass now (re-run this lane). Still red: (1) criterion 1 needs T-7665 status done; it is blocked (its yield-stamp code is not on trunk). (7) criterion 7 needs T-8232 done; it is active. (6) its verify (grep run_service_on over plugin/lib plugin/tests) matches the T-7822 user-only guard _run_service_on in fmguard.py, which m…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8459: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:11:36Z created
- 2026-12-03T17:47:56Z dropped: done on trunk: Merge T-8459 is commit 1082b3958f on foreman/build
## Follow-ups captured
