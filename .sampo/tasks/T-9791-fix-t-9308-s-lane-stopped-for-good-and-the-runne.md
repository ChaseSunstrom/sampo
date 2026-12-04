---
id: T-9791
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:36Z
updated: 2026-12-02T00:30:36Z
asked: derived
trigger: lane-stuck
trigger_key: 47100f29e73e09dd
inferred_deps: [T-9308]
inferred_why: T-9308: named in its request
---
# FIX: T-9308's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9308's lane stopped for good, and the runner won't resume it
> lane stuck: T-9308
> CONTEXT: lane ~/.claude/foreman.lanes/T-9308 at b52c9de6616f holds its work. Its last reasons: - 2026-12-01T08:15:35Z blocked: DurableWrites fix done and green (its 2 tests pass alone, in the full module run, and in the pytest run: 723 passed). Closing needs the whole test_hooks file green, and the one remaining failure there is Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint, which is T-9307's task (running in its own lane). Fix change is uncommitted in this lane: p…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9308: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:36Z created
## Follow-ups captured
