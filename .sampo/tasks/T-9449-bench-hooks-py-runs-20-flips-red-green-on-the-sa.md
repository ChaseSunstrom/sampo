---
id: T-9449
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T14:01:29Z
updated: 2026-12-03T18:43:46Z
asked: derived
---
# bench_hooks.py --runs 20 flips red/green on the same tree under load (load ~1.5/core,…
## Raw request
> bench_hooks.py --runs 20 flips red/green on the same tree under load (load ~1.5/core, CPU pressure 34-46%): a full sampo check goes red on noise and blocks closes; judge by CPU time more robustly or retry once before failing
## Interpretation
Reading 1 (chosen): the hook latency gate (python3 plugin/tests/bench_hooks.py --runs 20, also run by selfgate._bench per tree) goes red on one noisy pass at load ~1.5 a core and CPU pressure 34-46% although the tree is unchanged; make the verdict robust by re-measuring only the hooks that failed once and judging those by the retry, so a one-pass noise spike passes and a real regression (red in both passes) still fails. Reading 2 (ruled out): loosen budgets or drop the p95 rule, because a code regression must still fail the gate and the budgets are the contract (BUILD_PROMPT 2.8); Reading 3 (ruled out): change within() again to another statistic, because T-3821 and T-4029 already moved busy machines to the CPU median and the flips remain at the retry level.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A hook over budget on the first pass and within it on the retry makes the bench exit 0 and report retried; a hook over budget on both exits 1 — verify with `python3 plugin/tests/test_bench_hooks.py BenchRetry`
- [ ] The existing bench verdict tests still pass (within, stage_ok, scratch-project isolation) — verify with `python3 plugin/tests/test_bench_hooks.py Verdict`
- [ ] The bench still runs end to end and prints its table with the retry flag absent on a green first pass — verify with `python3 plugin/tests/bench_hooks.py --runs 2 --json`
## Non-goals
## Approach (options → choice → why)
Option 1: in bench_hooks.py add run_bench_retried(runs): run_bench once, then run_bench(runs, only=failed names) once more for the hooks that were not ok, merge the retry's entries over the first (flagged retried: true), and have main() use it, with --no-retry to turn it off; likely outcome: a spike passes, a regression fails twice, cost is one extra pass only on a red run. Option 2: use-what-exists: raise the busy test (PRESSURE_BUSY) or take a trimmed CPU median in within(); likely outcome: fewer flips but a quiet-looking machine with a real spike still goes red, and it moves the threshold for doctor and stage_ok too. Option 3: do-less: only print a warning on a busy machine and exit 0; fails if: a real regression under load slips through the gate. Option 4: retry the whole bench from the caller (selfgate and the configured check); fails if: every caller needs its own loop and a doubled full pass costs minutes. Choice 1 (75%): smallest change at the one place all callers share (main, so selfgate._bench and the check gate both get it), re-measures only the failing hooks, keeps the single-pass run_bench that doctor imports unchanged.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add test class BenchRetry to plugin/tests/test_bench_hooks.py with run_bench mocked: first pass has one hook not ok, retry ok gives exit 0 and retried true; both red gives exit 1; all green runs the bench once (red first)  <- CURRENT
2. [ ] Add run_bench_retried(runs) to plugin/tests/bench_hooks.py (retry only the failed fixtures via only=, merge, flag retried) and call it from main() for the table, --json and --inject paths, with a --no-retry switch; print a line naming each retried hook
3. [ ] Run the bench tests and the --runs 2 --json smoke, then update the module docstring and one CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/test_bench_hooks.py BenchRetry` → ✗ exit 1 · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [world c30dcdb9a4] (2026-12-03T18:43:46Z)
- (ac 3) `python3 plugin/tests/bench_hooks.py --runs 2 --json` → ✗ exit 1 · } / } [ran] [world c30dcdb9a4] (2026-12-03T18:43:46Z)
## Log
- 2026-12-01T14:01:29Z created
## Follow-ups captured
