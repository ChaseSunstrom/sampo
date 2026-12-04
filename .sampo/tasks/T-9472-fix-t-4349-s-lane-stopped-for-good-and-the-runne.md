---
id: T-9472
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:20Z
updated: 2026-12-03T17:39:13Z
asked: derived
trigger: lane-stuck
trigger_key: 38083693fb2b03d5
inferred_deps: [T-4349]
inferred_why: T-4349: named in its request
---
# FIX: T-4349's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-4349's lane stopped for good, and the runner won't resume it
> lane stuck: T-4349
> CONTEXT: lane ~/.claude/foreman.lanes/T-4349 at c73ec7e1e71d holds its work. Its last reasons: - 2026-11-30T10:34:49Z blocked: Criteria 1-4 met and verified: sync, --onto, --dry-run, docs union, stops, land sync; the reviewer's HIGH (land --dry-run ran a real land) is fixed test-first. Blocked on criterion 5 (test_lanes green): 5 test_lanes tests are red on trunk 809a96a9dc too (captured to T-7310); test_lane_sync's land test is flaky on HEAD too (2 of 5 full runs, captured to T-5372). Unf…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-4349: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:20Z created
- 2026-12-03T17:39:13Z dropped: stale: T-4349 is active now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
