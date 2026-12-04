---
id: T-8793
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T11:02:39Z
updated: 2026-12-03T17:50:09Z
asked: derived
trigger: trunk-red
trigger_key: a8ad9ba38d130693
---
# Trunk red: test_guard.InterpreterWrites, test_guard.PluginChanges,…
## Raw request
> Trunk red: test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_sampo.SameAsFm, test_guard_writer_index.Allowed, test_guard_writer_index.Reach, test_guard_writer_index.Refused, test_pass4.GuardHeredoc, 3 left out
> 
> The full suite fails these classes on trunk before 3bccd04ed (the verify of T-5045 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-30T11:02:39Z created
- 2026-12-03T17:50:09Z dropped: stale: test_guard.InterpreterWrites/PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_sampo.SameAsFm, test_guard_writer_index.Allowed/Reach/Refused, test_pass4.GuardHeredoc green alone on trunk edfdf46c83 (61 tests OK)
## Follow-ups captured
