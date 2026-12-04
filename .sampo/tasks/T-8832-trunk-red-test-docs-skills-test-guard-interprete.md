---
id: T-8832
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T13:30:15Z
updated: 2026-12-03T17:50:13Z
asked: derived
trigger: trunk-red
trigger_key: da86f75b81d9810d
---
# Trunk red: test_docs.Skills, test_guard.InterpreterWrites, test_guard.PluginChanges,…
## Raw request
> Trunk red: test_docs.Skills, test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_sampo.SameAsFm, test_guard_writer_index.Allowed, test_guard_writer_index.Reach, test_guard_writer_index.Refused, 6 left out
> 
> The full suite fails these classes on trunk before 43920a1bd (the verify of T-5055 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-30T13:30:15Z created
- 2026-12-03T17:50:13Z dropped: stale: the named test_guard*/test_pass4 classes green alone on trunk edfdf46c83 (61 tests OK); test_docs.Skills green (44 tests OK)
## Follow-ups captured
