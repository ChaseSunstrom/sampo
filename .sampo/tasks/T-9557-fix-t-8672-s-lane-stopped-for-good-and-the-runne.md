---
id: T-9557
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:09Z
updated: 2026-12-01T15:47:09Z
asked: derived
trigger: lane-stuck
trigger_key: 54e19ddbe92bc75a
inferred_deps: [T-8672]
inferred_why: T-8672: named in its request
---
# FIX: T-8672's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8672's lane stopped for good, and the runner won't resume it
> lane stuck: T-8672
> CONTEXT: lane ~/.claude/foreman.lanes/T-8672 at 9652d5352f5a holds its work. Its last reasons: - 2026-11-30T11:04:13Z blocked: Steps 4 (T-8638) and 5 (T-8665) not built: the whole-tree scanner registry and gate-by-glob change are too large and perf-risky for this run (73 scanners unclassified). Step 3 is red only on two trunk reds outside this diff: test_lanes.BriefOversizeRefused (T-8771) and test_train.ExcuseSitesKnownRed (cli.py _no_target_smoke, T-7044); its matrix classes pass. Steps …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8672: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:09Z created
## Follow-ups captured
