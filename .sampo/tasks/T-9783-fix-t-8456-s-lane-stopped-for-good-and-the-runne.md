---
id: T-9783
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:12Z
updated: 2026-12-02T00:30:12Z
asked: derived
trigger: lane-stuck
trigger_key: 53030fd929154aca
inferred_deps: [T-8456]
inferred_why: T-8456: named in its request
---
# FIX: T-8456's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8456's lane stopped for good, and the runner won't resume it
> lane stuck: T-8456
> CONTEXT: lane ~/.claude/foreman.lanes/T-8456 at 968cb0bc5756 holds its work. Its last reasons: - 2026-12-01T03:52:59Z blocked: T-8175 is fixed and verified (marked_lane + _check_notes; ConflictMarkers red->green via sampo task prove; step 2 evidence recorded). Not finishable: T-8170's two criteria are still on this task, and sampo refuses to remove them because criterion 2 carries evidence (renumbering). T-8170 is dropped as no defect (close fields already come from lane trailers at land, …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8456: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:12Z created
## Follow-ups captured
