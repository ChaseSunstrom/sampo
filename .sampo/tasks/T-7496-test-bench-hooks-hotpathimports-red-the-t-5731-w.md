---
id: T-7496
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T22:23:20Z
updated: 2026-11-30T04:26:24Z
asked: derived
inferred_deps: [T-5584, T-5731]
inferred_why: T-5584: named in its request; T-5731: named in its request
done_in: T-8316
---
# test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading…
## Raw request
> test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading (hooks.py:7315) loads on every PreToolUse:Bash, so the hot-path test fails with or without T-5584
> (a follow-up captured on T-5584)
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
- 2026-11-27T22:23:20Z created
- 2026-11-29T23:25:49Z batched into T-8316
- 2026-11-30T04:26:24Z done in T-8316 (batch)
## Follow-ups captured
