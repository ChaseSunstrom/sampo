---
id: T-5918
type: PERFORMANCE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:06:59Z
updated: 2026-11-22T18:09:24Z
asked: derived
---
# test_bench_hooks.HotPathImports red: signal and contextlib load on the PreToolUse hot path
## Raw request
> test_bench_hooks.HotPathImports red: signal and contextlib load on the PreToolUse hot path
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the PreToolUse hook path imports neither signal nor contextlib at module level (lazy inside the functions that need them) — verify with `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Find which module on the hook path imports signal/contextlib at top level (hooks.py:13, killsafe?), move them into the functions; check the bench  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T18:06:59Z created
- 2026-11-22T18:09:24Z dropped: already green on trunk: T-5888 removed the top-level import signal; test_bench_hooks -k HotPathImports → OK (12:2x)
## Follow-ups captured
