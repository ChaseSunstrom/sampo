---
id: T-9733
type: FIX
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T23:11:11Z
updated: 2026-12-03T17:49:40Z
asked: derived
trigger: lane-stuck
trigger_key: bc489d4b0c4c24da
inferred_deps: [T-8408, T-9720]
inferred_why: T-8408: named in its request; T-9720: named in its request
---
# FIX: T-8408's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8408's lane stopped for good, and the runner won't resume it
> lane stuck: T-8408
> CONTEXT: lane ~/.claude/foreman.lanes/T-8408 at 68720306a6cb holds its work. Its last reasons: - 2026-12-01T23:09:25Z blocked: criterion 4 (test_outside -k two_tracks) matches no test: the outside test is test_default_fanout_researches_all_four_tracks (four tracks, not two). Needs a decision: rewrite the criterion to the four-track name, or restore a two-track test. All other criteria and the batch's 12 steps are done; affected modules 2283 run, 4 red (2 pre-existing AfterSession T-9720, 1…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8408: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T23:11:11Z created
- 2026-12-03T17:49:40Z dropped: stale: T-8408 unblocked 2026-12-03T06:28Z, lane removed, fresh builder brief written 06:33Z (status planned); criterion-4 decision no longer holds it
## Follow-ups captured
