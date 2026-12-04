---
id: T-10110
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:09:26Z
updated: 2026-12-02T17:09:26Z
asked: derived
trigger: lane-stuck
trigger_key: 9aea13b900109294
inferred_deps: [T-6623]
inferred_why: T-6623: named in its request
---
# FIX: T-6623's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6623's lane stopped for good, and the runner won't resume it
> lane stuck: T-6623
> CONTEXT: lane ~/.claude/foreman.lanes/T-6623 at ba3e6914a4d2 holds its work. Its last reasons: - 2026-12-02T16:49:24Z blocked: Partly done, commit ba3e6914a4 on foreman/T-6623. Landed with green tests: T-3622 (failed calls counted per call, so 8 workers run 8 at once; test_moons_scale -k failures_per_call, test_small_cards -k failures_per_call), T-3624 (a local writer's repair round skipped under a third of its fresh yield; -k repair_skip_local), T-5780 (grounding row only on change, built…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6623: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:09:26Z created
## Follow-ups captured
