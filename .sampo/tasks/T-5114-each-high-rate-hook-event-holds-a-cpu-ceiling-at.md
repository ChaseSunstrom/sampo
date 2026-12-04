---
id: T-5114
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/bench_hooks.py, plugin/tests/fixtures/hook_payloads.json, plugin/tests/test_hook_cpu_budgets.py]
depends_on: [T-5105, T-5111, T-4137]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: hookgate
big_sig: 8f235fca
harness_plan: big
batched_in: T-6776
---
# Each high-rate hook event holds a CPU ceiling at merge
## Raw request
> Child hookgate of T-4312 (Ten percent CPU at a hundred agents): Each high-rate hook event holds a CPU ceiling at merge
## Interpretation
T-4312's Design, the interfaces this child touches:
- none names its files: read T-4312's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] the bench times PreToolUse Bash through hooks/fast and PostToolUse Read and Bash, each event's CPU p50 is held to its ratio to bare python with its allowance printed beside, and an over-ratio event fails in two windows naming it — verify with `python3 plugin/tests/run.py test_hook_cpu_budgets`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_hook_cpu_budgets with a fake timer, then the fixtures, the fast entry and the CPU ratios in bench_hooks  <- CURRENT
2. [ ] add the Live class that runs those events in the suite the train runs, reusing speed_promises' two windows and the runner factor by import, and printing the CPU seconds it adds
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:11Z set depends_on=['T-5105', 'T-5111', 'T-4137']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
