---
id: T-10121
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:11:20Z
updated: 2026-12-03T17:47:52Z
asked: derived
trigger: lane-stuck
trigger_key: ec41acfc1f5635b9
inferred_deps: [T-8356]
inferred_why: T-8356: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8356's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8356's lane stopped for good, and the runner won't resume it
> lane stuck: T-8356
> CONTEXT: lane ~/.claude/foreman.lanes/T-8356 at e6dead9ee54c holds its work. Its last reasons: - 2026-12-02T03:36:26Z blocked: Scope no longer matches the red. The five members' three-file scope fixes only part of it: the lane's changes (art-card skip under FOREMAN_CHROME=none, LanePilot fixture branch, custompanels classification, Unreadable and BriefInLane green) are uncommitted on foreman/T-8356. Main 794a8296 (tests run 46785509289, 2026-12-02 01:13) is still red with 17 distinct ubunt…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8356: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:11:20Z created
- 2026-12-03T17:47:52Z dropped: stale: T-8356 is planned again (updated 2026-12-03T07:35Z) after re-scope, no longer stuck
## Follow-ups captured
