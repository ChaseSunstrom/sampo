---
id: T-7036
type: PERFORMANCE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T00:42:11Z
updated: 2026-11-29T23:27:00Z
asked: derived
batched_in: T-8375
---
# Sampo next takes 3.1 s wall / 2.3 s CPU (measured 2026-11-27; sampo task show 0.11 s,…
## Raw request
> PERF: sampo next takes 3.1 s wall / 2.3 s CPU (measured 2026-11-27; sampo task show 0.11 s, --version 0.016 s). It runs every turn and in hooks, so profile it (python -X importtime + cProfile), cut the hot path to under 300 ms, and keep a test budget so it cannot creep back. If the cost is recomputing pipeline/throughput facts, cache them keyed on state mtimes or serve them from a persistent warm process (one daemon shared by hooks and next) rather than a rewrite in another language.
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
- 2026-11-27T00:42:11Z created
- 2026-11-29T19:54:12Z measured 2026-11-29: fm next now 8.5-10 s (3.1 s on 2026-11-27). cProfile: concerns fold re-runs every call 5.9 s, 349 git forks 2.8 s, stop_causes + recovery_line 2.4 s, parse_ts 477k calls. Fix: incremental fold cache keyed by ledger offset, batched or cached git (T-5799/T-6216), parse_ts memo; target under 1 s. Not a Rust job: forks and folds, not interpreter speed.
- 2026-11-29T23:27:00Z batched into T-8375
## Follow-ups captured
