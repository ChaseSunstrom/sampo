---
id: T-6942
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T19:49:52Z
updated: 2026-11-29T23:26:34Z
asked: derived
batched_in: T-8354
---
# Catch it earlier (T-5888): LazyPatterns and HotPathImports caught it, but only on a…
## Raw request
> T-5888 (Trunk red: test_core.LazyPatterns (module-level patterns compiled at import in fmguard.py:6678, 6729, 6981 and hooks.py:4494-4499) and test_bench_hooks.HotPathImports (a signal import on the hook hot path); both slow every hook call) wasn't caught before it shipped: LazyPatterns and HotPathImports caught it, but only on a trunk run; lanes that touched fmguard.py or hooks.py did not run them, so the red reached trunk.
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
- 2026-11-26T19:49:52Z created
- 2026-11-29T23:26:34Z batched into T-8354
## Follow-ups captured
