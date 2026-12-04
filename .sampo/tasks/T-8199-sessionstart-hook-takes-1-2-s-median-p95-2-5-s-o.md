---
id: T-8199
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T19:52:43Z
updated: 2026-12-02T18:37:04Z
asked: derived
batched_in: T-8461
---
# SessionStart hook takes 1.2 s median (p95 2.5 s) on 719 starts a day and PreCompact 467 ms on 453: profile both and cut each under 300 ms
## Raw request
> SessionStart hook takes 1.2 s median (p95 2.5 s) on 719 starts a day and PreCompact 467 ms on 453: profile both and cut each under 300 ms
## Interpretation
Reading 1: make the two hooks fast by removing repeated ledger folds and git subprocesses on their path. Reading 2: move them to Rust; ruled out until the profile shows interpreter time, not forks and folds, dominates (fm next's profile: 349 git forks and a 475k-row fold).
## Assumptions (confidence)
## Acceptance criteria
- [ ] SessionStart and PreCompact medians under 300 ms on the hook bench at the same load, NUMBERS before and after in the close — verify with `python3 plugin/tests/run.py test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
1) cache the folds keyed by ledger offset, fails if: a stale cache hides a new concern 2) use what exists: concerns.fold incremental state and T-5799's per-lane tip cache 3) do less: drop sections the session never reads. Choice 1+2: the profile of fm next shows the same fold and git calls dominate
## Risks and rollback
## Execution prompt
## Steps
1. [ ] cProfile one SessionStart and one PreCompact on the real project; list the top 5 costs  <- CURRENT
2. [ ] cut the top costs: cache or skip ledger folds and git forks on the hook path
3. [ ] bench before and after
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T19:52:43Z created
- 2026-11-29T23:28:41Z batched into T-8461
## Follow-ups captured
- [ ] PERFORMANCE: content_hash walks unbounded under the PreToolUse guard (plugins.py ~551-557, called from hooks.py ~4413): bound it by the hook deadline (f-d249f5d6 discovered)
