---
id: T-9561
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:20Z
updated: 2026-12-03T17:41:19Z
asked: derived
trigger: lane-stuck
trigger_key: be324d9cd3888671
inferred_deps: [T-9005]
inferred_why: T-9005: named in its request
---
# FIX: T-9005's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9005's lane stopped for good, and the runner won't resume it
> lane stuck: T-9005
> CONTEXT: lane ~/.claude/foreman.lanes/T-9005 at 410576977856 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (adversary): MEDIUM plugin/lib/sampo/bench_swe.py:123 The model can write a root spoof-0.0.dist-info/ with an entry_points.txt declaring a [pytest11] plugin and a root spoof / (adversary): MEDIUM plugin/lib/sampo/bench_swe.py:124 TEST_CODE matches only a file named pytest.py, so a model's root packag…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9005: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:20Z created
- 2026-12-03T17:41:19Z dropped: stale: T-9005 lane removed and task unblocked (status planned) 2026-12-03
## Follow-ups captured
