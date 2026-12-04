---
id: T-5358
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T12:36:34Z
updated: 2026-11-19T13:33:26Z
base: 512eacb6e768148147cbedb17bdc1d6657feb206
base_tree: 4136ce2d74dd0e20dd44c07ae27d4bcebe0fbc01
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T12:36:38Z
plan0_scope: []
verified: ok
---
# Repair train 7's red left-out lanes: T-3339's KalevalaNight assertion, T-5069's armpick doc line, T-5076's hot-path signal import, T-5006's yardstick verb mention
## Raw request
> Repair train 7's red left-out lanes: T-3339's KalevalaNight assertion, T-5069's armpick doc line, T-5076's hot-path signal import, T-5006's yardstick verb mention
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] each repaired lane passes the classes train 7 named red, and is accepted again for train 8 — verify with `python3 plugin/tests/run.py test_night.KalevalaNight`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] merge trunk into each lane, fix what the train named, rerun those classes in the lane, accept again
## Resume here
## Docs impact
## Verification evidence
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a8ac414757f610849 && python3 plugin/tests/run.py test_night.KalevalaNight` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 8 at a time; slowest: ; cpu 3.5 s); 11 more green in the cache / OK [ran] [tree d6288751ac29] [world c30dcdb9a4] (2026-11-19T13:01:27Z)
- (ac 1) `python3 plugin/tests/run.py test_night.KalevalaNight` → exit 0 · Ran 11 tests in 8.2s (1 jobs, 8 at a time; slowest: KalevalaNight 2s; cpu 6.5 s) / OK [ran] [tree d6288751ac29] [world c30dcdb9a4] (2026-11-19T13:33:21Z)
- (audit self) `self: read each repair against the failure train 7 named (KalevalaNight assertIn landscape, the armpick backticks, the signal import, the bench yardstick backticks) and each conflict hunk side by side; every resolution keeps both sides; the four repaired lanes were accepted again and their checks started` → no findings [tree d6288751ac29] (2026-11-19T13:33:21Z)
## Log
- 2026-11-19T12:36:34Z created
- 2026-11-19T12:36:38Z focused
- 2026-11-19T12:36:38Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T12:36:47Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_night.KalevalaNight`
- 2026-11-19T13:01:35Z red before the repair: train 7's gate on the merged tree failed test_night.KalevalaNight (assertIn('landscape') at test_night.py:337), test_docexamples.DocExamples (MASTER.md armpick line), test_bench_hooks.HotPathImports (signal@hooks.py:3422) and fm doctor self docs (bench yardstick), record in the run cache under sampo-train-h20iqruo; green after: KalevalaNight 11 tests green at T-3339's tip 291644a15 (this evidence), the builders' reruns for T-5069, T-5076 and T-5006
- 2026-11-19T13:32:59Z scope: the edits are in lane worktrees, not trunk: T-3339's test_night assertion, conflict resolutions after trunk merges in T-5059 (docs/board.md), T-4865 (test_lane_train.py), T-3268 and T-4988 (run.py), T-3105 (night.py, live.css), T-3958 (fmguard.py); each lands with its own task
- 2026-11-19T13:33:26Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4935 [FIX S, active, 3 steps] A test's sampo doctor --repair builds the native fast path of the tree under test (ViewsRepair's timeouts) and reads the real HOME
- research T-4865-review: Verdict:** approve with nits. [stale: docs/map/files-lib-6.md, plugin/tests/run.py changed since it was written]
- T-3963 [PERFORMANCE M, done, 3 steps] Builder lanes go red in the merge train on checks their targeted runs never touch: train… — lesson: a freshness tripwire on a slow …
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- similar past tasks were M: consider --tier M
## Regression test
The regressions are each lane's own tests on the merged tree, which train 8's gate reruns: test_night.KalevalaNight (T-3339), test_docexamples.DocExamples (T-5069), test_bench_hooks.HotPathImports (T-5076), sampo doctor's self docs (T-5006). Red: train 7's gate record; green: the lanes' reruns after the repair.
## Lessons
- A lane that changes a default (landscape opt-in) breaks other lanes' tests that assumed it; the train's bisection blames it only once those tests have landed, so merge trunk into a lane before its train, not after
