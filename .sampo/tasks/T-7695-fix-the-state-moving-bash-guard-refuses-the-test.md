---
id: T-7695
type: FIX
tier: S
status: captured
priority: urgent
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-11-28T13:32:32Z
updated: 2026-11-29T23:27:10Z
asked: derived
inferred_deps: [T-6678]
inferred_why: T-6678: named in its request
group: test-runner guard refusals
batched_in: T-8383
---
# FIX: the state-moving Bash guard refuses the test runner's own command (python3…
## Raw request
> FIX: the state-moving Bash guard refuses the test runner's own command (python3 plugin/tests/run.py test_run_cache, no TMPDIR set in the shell) with 'this command sets TMPDIR and runs Sampo's code', so no sampo run worker can run its tests (T-6678 blocked on it). Repro: the bare command from the lane root, no pipe, no cd. Expected: the runner's own command passes Rule A as its docstring says (state_env_run, plugin/lib/fmguard.py:8617).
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
- 2026-11-28T13:32:32Z created
- 2026-11-29T23:27:10Z batched into T-8383
## Follow-ups captured
