---
id: T-10108
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:09:03Z
updated: 2026-12-03T17:50:01Z
asked: derived
trigger: lane-stuck
trigger_key: 72943ee6df8e900d
inferred_deps: [T-4343]
inferred_why: T-4343: named in its request
---
# FIX: T-4343's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-4343's lane stopped for good, and the runner won't resume it
> lane stuck: T-4343
> CONTEXT: lane ~/.claude/foreman.lanes/T-4343 at 4ced5e57a0d0 holds its work. Its last reasons: - 2026-12-02T08:36:32Z blocked: Premise not reproduced: the 600-char 23-id loop is decided in 0.02-0.06 s CPU with 0-2 child spawns in-process, and the real hook (hooks/hook) answers it in 0.16-0.46 s wall at load 45-60 with 1 git spawn. No per-id spawn exists to bound, so the red-first test cannot fail: ManyIds (2 tests, added to plugin/tests/test_guard_latency.py) passes on the current code; st…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-4343: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:09:03Z created
- 2026-12-03T17:50:01Z dropped: stale: T-4343 is dropped (premise not reproduced), so its lane needs no recovery
## Follow-ups captured
