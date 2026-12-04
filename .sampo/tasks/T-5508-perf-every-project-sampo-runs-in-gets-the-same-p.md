---
id: T-5508
type: PERFORMANCE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:39:41Z
updated: 2026-11-26T01:50:30Z
inferred_deps: [T-5486, T-5505]
inferred_why: T-5486: named in its request; T-5505: named in its request
batched_in: T-6695
---
# PERF: every project Sampo runs in gets the same performance as Sampo's own repo, not…
## Raw request
> PERF: every project Sampo runs in gets the same performance as Sampo's own repo, not just foreman: the user, 2026-11-21: "also with all performance improvements and what not, and you may need even more for this, it shouldn't just be specific to sampo, like other sessions should still be super performant as well, etc." Today the coverage-keyed test cache, the per-function units (T-5499), the machine test budget and the uncached-verify cadence only work for foreman's plugin/tests/run.py; kith (cargo), yeerr (pytest and Playwright) and JARVIS run their gates in full every time. A complete version: a project-agnostic gate cache (a gate or test command is skipped when the files it reads are unchanged since it last passed, keyed by content hash, per command); per-stack affected selection (cargo: touched crates and their dependents; pytest: tests that import the changed modules; Playwright: specs whose pages changed); shared build caches for every lane (sccache for Rust, already T-5486); every session's harness and children in its own systemd slice with a CPU weight so no session starves another; the per-session 10% budget (T-5505) measured and reported for every session, not only this one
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
- 2026-11-22T01:39:41Z created
- 2026-11-26T01:50:30Z batched into T-6695
## Follow-ups captured
