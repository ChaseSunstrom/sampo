---
id: T-3712
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T19:58:58Z
updated: 2026-11-26T01:50:21Z
trigger: ci-red
trigger_key: 09aeed4b8bce88fb
batched_in: T-6678
---
# FIX: CI on main is red at a08e01b (tests)
## Raw request
> FIX: CI on main is red at a08e01b (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/a08e01b0ef7b564687d794268a49175b0192cd4a
> CI-red: a08e01b0ef7b564687d794268a49175b0192cd4a
## Interpretation
CI run 42405607320 (main at a08e01b, 2026-11-07 19:19 UTC); the failing log is saved in the main session's scratchpad as ci_42405607320.log.
- Linux (ubuntu 3.12 and 3.14, which block the run): test_guard_latency 'many cd x &&' took 4.78 s CPU against its 4.0 bar, and test_guard.TokenFallback.test_unfollowable_cds_before_substitutions_are_judged_fast took 7.15 s against 6. The guard's cd analysis got slower; suspect T-3683's loop unrolling and the cd and pipe work since the last green run (16:49 UTC, 42393250872). Bisect the guard commits between them with the two tests and make the cd paths fast again. Never just raise the bars: the guard runs on every Bash call by every agent.
- macOS (3.14, experimental): Linux-only assumptions in new tests.
  - test_run_cache.Recorder runs bwrap and Linux programs.
  - test_slots.Idle tests sched_idle.
  - test_cli_speed.SharedServer, test_repro.Run, test_bench_hooks.HotPathImports, test_perf_bench, test_finished_lanes_batch, test_lanes.Lanes (session lane tests) and test_smith_early_done also fail.
  - Fix each at its cause; skip only where the feature is Linux-only by design, and say so in the skip reason.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the two Linux guard latency tests pass with their current bars on a cold run — verify with `python3 plugin/tests/run.py test_guard_latency test_guard`
- [ ] the macOS failures are fixed or skipped with a Linux-only reason — verify with `python3 plugin/tests/run.py test_run_cache test_slots test_cli_speed test_repro test_bench_hooks test_perf_bench test_finished_lanes_batch test_smith_early_done`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T19:58:58Z created
- 2026-11-07T20:20:33Z Linux latency failures measured: the guard case is 0.73 s CPU at both the last green commit (98e4ec442) and now, but 2.00 s under run.py's coverage recorder python (2.7x); CI records too, so the bars break there. Not a guard regression: the recorder's stat/access wrappers. Sent to T-3691's builder (recorder trim) with guardtime.py; macOS portability stays here.
- 2026-11-26T01:50:21Z batched into T-6678
## Follow-ups captured
