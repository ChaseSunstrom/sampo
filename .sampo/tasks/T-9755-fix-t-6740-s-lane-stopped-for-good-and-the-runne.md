---
id: T-9755
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:46Z
updated: 2026-12-03T17:43:01Z
asked: derived
trigger: lane-stuck
trigger_key: 5dba514513010334
inferred_deps: [T-6740]
inferred_why: T-6740: named in its request
---
# FIX: T-6740's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6740's lane stopped for good, and the runner won't resume it
> lane stuck: T-6740
> CONTEXT: lane ~/.claude/foreman.lanes/T-6740 at 6f55c5dc8d03 holds its work. Its last reasons: - 2026-11-30T17:19:22Z blocked: Partly done, two members not started. Done with evidence: T-4298 (step 1: per-verb parser segments, NOT_SHARED in run.py), T-5977 (step 3: advisory _build_parser lease, lanes._lease_clashes skips it), T-6040 and T-6069 (steps 4-5: live.board memo on the stamp plus tasks listing, FRAME_MAX_S, BoardMemo 3 OK, test_live 97 OK). Not started: T-5696 (speed budget: no te…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6740: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:46Z created
- 2026-12-03T17:43:01Z dropped: stale: T-6740 was unblocked 2026-12-03T06:05:48Z (status planned, lane removed); the stuck state this asked a person to clear is cleared
## Follow-ups captured
