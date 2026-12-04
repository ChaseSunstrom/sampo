---
id: T-9492
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:15Z
updated: 2026-12-03T17:40:48Z
asked: derived
trigger: lane-stuck
trigger_key: 215238adc8daf69b
inferred_deps: [T-6615]
inferred_why: T-6615: named in its request
---
# FIX: T-6615's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6615's lane stopped for good, and the runner won't resume it
> lane stuck: T-6615
> CONTEXT: lane ~/.claude/foreman.lanes/T-6615 at 6744c90ebfbc holds its work. Its last reasons: - 2026-11-29T22:21:42Z blocked: Partly done on lane commit 6744c90ebf: T-3159 sampo worklog (criterion 1 and step 1 green), T-3458 Rune page and nav now Kalevala (step 3 page part green). Left undone: T-3458 demo video rerecord (no recording here); T-3438 and T-3919 resume and hold-off (no reproduced defect; the GitHub push and merging finished work need the user's grant); T-3756 performance regr…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6615: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:15Z created
- 2026-12-03T17:40:48Z dropped: stale: T-6615 is planned now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
