---
id: T-5117
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/native/DECISIONS.json, plugin/tests/test_rust_candidates.py]
depends_on: [T-5111, T-5113, T-5114, T-5030]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: rustrows
big_sig: 22a08afe
harness_plan: big
batched_in: T-6776
---
# Each hot path over its allowance has a Rust decision with its numbers
## Raw request
> Child rustrows of T-4312 (Ten percent CPU at a hundred agents): Each hot path over its allowance has a Rust decision with its numbers
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, in a lane: T-5028 hot read verbs (status, task list, queue) in PROMISES; T-5030 plugin/native/DECISIONS.json and test_native_decisions, the Rust decision ledger; T-4137 the live hook bench's runner flake (a runner factor); T-5000 hook caches skip fsync (write_atomic durable=False); T-4988 agents' scopes yield the CPU (cpu.idle, sampo cpu idle); T-5005 plugin/lib/sampo/measure.py and its MEASURES registry
- decision: Rust only per path with its number: every forecast line over its allowance has a DECISIONS.json row in T-5030's shape (keep, port or rejected; python ms, native ms; an estimate marked as one)
## Assumptions (confidence)
## Acceptance criteria
- [ ] every forecast line over its allowance in the fixture has a DECISIONS.json row, and rows for PostToolUse Read, Grep and Glob, PreToolUse Bash (T-3915) and the fast launcher's checks carry python and native ms, an estimate marked — verify with `python3 plugin/tests/run.py test_rust_candidates`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_rust_candidates, then the rows from the forecast's ranking and the hook bench's numbers  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:11Z set depends_on=['T-5111', 'T-5113', 'T-5114', 'T-5030']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
