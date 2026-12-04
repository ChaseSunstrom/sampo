---
id: T-9548
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:44Z
updated: 2026-12-03T17:41:37Z
asked: derived
trigger: lane-stuck
trigger_key: b60c9f4c4ccf9616
inferred_deps: [T-8375]
inferred_why: T-8375: named in its request
dropped_as: mistake
---
# FIX: T-8375's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8375's lane stopped for good, and the runner won't resume it
> lane stuck: T-8375
> CONTEXT: lane ~/.claude/foreman.lanes/T-8375 at 33af694c8309 holds its work. Its last reasons: - 2026-11-30T05:08:48Z blocked: Step 1 (T-7013) done: evidence recorded. Step 2 (T-7036) not met on the real project. sampo next still takes ~2.3 s CPU and 4-5 s wall (load 28-30 on 16 cores) on the 120 MB ledger. Changes made: all_touches keeps one ledger pass per process (core.py); concerns._captures_indexed reads captures through the kind index instead of a line-by-line walk (cProfile 2.26 s t…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8375: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:44Z created
- 2026-12-03T17:40:32Z dropped: stale: T-8382 lane removed and task unblocked (status planned, builder brief written) 2026-12-03
- 2026-12-03T17:41:33Z the drop was a mistake (restored)
- 2026-12-03T17:41:33Z set status=captured
- 2026-12-03T17:41:37Z triage: wrongly dropped earlier with T-8382's reason; T-8375 is still blocked with its lane present, restored to captured
## Follow-ups captured
