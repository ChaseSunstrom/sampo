---
id: T-5888
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T16:27:20Z
updated: 2026-11-26T19:50:11Z
asked: derived
builder_model: sonnet
base: ae42252a967396129684a9827c6142bac9b445a9
base_tree: bf1745c7d473165bbe0fb755c701e22f65c4cc37
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:27:33Z
plan0_scope: []
builder_returned: 2026-11-22T16:37:08Z
pilot_for: 2026-11-22T16:37:08Z
lane_stop: merged 2026-11-22T17:54:37Z
review_tree: 9597770d1c5a
ptier: small
ptier_why: claimed S
verified: strong
---
# Trunk red: test_core.LazyPatterns (module-level patterns compiled at import in fmguard.py:6678, 6729, 6981 and hooks.py:4494-4499) and test_bench_hooks.HotPathImports (a signal import on the hook hot path); both slow every hook call
## Raw request
> Trunk red: test_core.LazyPatterns (module-level patterns compiled at import in fmguard.py:6678, 6729, 6981 and hooks.py:4494-4499) and test_bench_hooks.HotPathImports (a signal import on the hook hot path); both slow every hook call
## Interpretation
Found 2026-11-22 10:40 while checking T-5881's builder note; both red on foreman/build 5b9cdc67c+. Recent merges added module-level re.compile and an import to the hook path; every tool call pays them.
## Assumptions (confidence)
## Acceptance criteria
- [x] both classes green and the hook modules compile no module-level pattern — verify with `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] find the commits that added the patterns and the signal import (git log -S)
2. [x] make them lazy (c.lazy or inside the function) without changing behaviour; run the guard suites
## Resume here
## Docs impact
none: no behaviour or interface changed
## Verification evidence
- `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 5 tests in 18.5s (2 jobs, 16 at a time; slowest: HotPathImports 4s, LazyPatterns 0s; cpu 8.2 s; waited 7 s of 18 s wall for a slot (35%), 8 s summed over jobs) / FAILED (2 classes: test_bench_hooks.HotPathImports, test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree 9597770d1c5a] [world c30dcdb9a4] (2026-11-22T16:28:51Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → exit 0 · Ran 5 tests in 5.3s (2 jobs, 16 at a time; slowest: HotPathImports 4s, LazyPatterns 0s; cpu 4.9 s) / OK [ran] [tree 9597770d1c5a] [world c30dcdb9a4] (2026-11-22T16:28:51Z)
- (step 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → exit 0 · Ran 5 tests in 5.0s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s, LazyPatterns 0s; cpu 4.8 s) / OK [ran] [tree 9597770d1c5a] [world c30dcdb9a4] (2026-11-22T16:36:52Z)
- (step 2) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → exit 0 · Ran 5 tests in 5.4s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s, LazyPatterns 0s; cpu 4.9 s) / OK [ran] [tree 9597770d1c5a] [world c30dcdb9a4] (2026-11-22T16:36:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9597770d1c5a] (2026-11-25T23:56:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9597770d1c5a] (2026-11-25T23:56:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9597770d1c5a] (2026-11-25T23:56:18Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 6 tests in 8.5s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, LazyPatterns 0s; cpu 8.4 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [tree bcc224e8e682] [world c30dcdb9a4] (2026-11-26T00:10:43Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 6 tests in 5.7s (2 jobs, 16 at a time; slowest: HotPathImports 5s, LazyPatterns 0s; cpu 5.7 s) / FAILED (1 classes: test_bench_hooks.HotPathImports) [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T01:07:04Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 6 tests in 4.7s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.0 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [tree 9d741c7e7ce8] [world c30dcdb9a4] (2026-11-26T02:56:59Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 6 tests in 6.9s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 3s, HotPathImports.test_the_hot_events_load_no_heavy_module 3s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 7.0 s) / FAILED (1 classes: test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module) [ran] [tree 3cccfe0cddc9] [world c30dcdb9a4] (2026-11-26T03:14:53Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → ✗ exit 1 · Ran 6 tests in 7.0s (2 jobs, 16 at a time; slowest: HotPathImports 6s, LazyPatterns 0s; cpu 7.0 s) / FAILED (1 classes: test_bench_hooks.HotPathImports) [ran] [tree 5938b44c8b4c] [world c30dcdb9a4] (2026-11-26T04:08:40Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports` → exit 0 · Ran 6 tests in 7.9s (2 jobs, 16 at a time; slowest: HotPathImports 7s, LazyPatterns 0s; cpu 7.8 s) / OK [ran] [tree db956a7b9c1b] [world c30dcdb9a4] (2026-11-26T19:49:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 461e0b588)` → as recorded before the merge, after lane tip 461e0b588 [tree db956a7b9c1b] (2026-11-26T19:49:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 461e0b588)` → as recorded before the merge, after lane tip 461e0b588 [tree db956a7b9c1b] (2026-11-26T19:49:38Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 461e0b588)` → as recorded before the merge, after lane tip 461e0b588 [tree db956a7b9c1b] (2026-11-26T19:49:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 461e0b588)` → as recorded before the merge, after lane tip 461e0b588 [tree db956a7b9c1b] (2026-11-26T19:49:38Z)
## Log
- 2026-11-22T16:27:20Z created
- 2026-11-22T16:27:21Z set priority=urgent
- 2026-11-22T16:27:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5888.builder.md
- 2026-11-22T16:27:33Z focused
- 2026-11-22T16:27:33Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:37:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T17:54:37Z merged worktree-agent-a0af4da36697a5cdd in merge train
- 2026-11-26T00:10:44Z land: close refused: T-5888 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports → ✗ exit 1 · Ran 6 tests in 8.5s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, LazyPatterns 0s; cpu 8.4 s) / FAILED (1 classes… @ dc10a6736c2e 461e0b588 bdf0247cafc6
- 2026-11-26T01:07:05Z land: close refused: T-5888 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports → ✗ exit 1 · Ran 6 tests in 5.7s (2 jobs, 16 at a time; slowest: HotPathImports 5s, LazyPatterns 0s; cpu 5.7 s) / FAILED (1 classes: test_bench_hooks.HotPathImports); test_bench_hooks.HotPathImports; its lane is kept @ e3f17cc3f01e 461e0b588 acd0dbcb1f1c
- 2026-11-26T02:56:59Z land: close refused: T-5888 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports → ✗ exit 1 · Ran 6 tests in 4.7s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder… @ cb1bcbaa751b 461e0b588 6f6c3a71510c
- 2026-11-26T03:14:53Z land: close refused: T-5888 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports → ✗ exit 1 · Ran 6 tests in 6.9s (4 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 3s, HotPathImports.test_the_hot_events_load_no_heavy_module 3s, HotPathImports.test_core_finds_tempfiles_folder… @ 0450ab4d7fb0 461e0b588 1db086fdd5e1
- 2026-11-26T04:08:40Z land: close refused: T-5888 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core -k LazyPatterns test_bench_hooks -k HotPathImports → ✗ exit 1 · Ran 6 tests in 7.0s (2 jobs, 16 at a time; slowest: HotPathImports 6s, LazyPatterns 0s; cpu 7.0 s) / FAILED (1 classes: test_bench_hooks.HotPathImports); test_bench_hooks.HotPathImports; its lane is kept @ 93277a40ce1e 461e0b588 067df1da45ef
- 2026-11-26T19:49:46Z done
- 2026-11-26T19:49:46Z land: close commit pending
- 2026-11-26T19:50:09Z committed 364fc36e9 (1 file)
- 2026-11-26T19:50:10Z land: close committed
- 2026-11-26T19:50:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0af4da36697a5cdd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5553 [FIX M, active, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTE…
- T-2020 [PERFORMANCE M, done, 2 steps] Hooks compile regexes on first use: importing fmcore, fmguard and fmhooks compiles none of their 191 module-level patterns — lesson…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
## Close fields
CHANGELOG: The hook modules compile no pattern at import and no longer import `signal` on the hot path, so `LazyPatterns` and `HotPathImports` pass again (T-5888).
TITLE: Hook modules compile no pattern and import no signal at load (T-5888)
LESSON: A class that guards the hook hot path goes red by one slipped `re.compile` or import; new module-level patterns in hook modules should use `lazy` from the start.
NUMBERS: none: lazy compile is correctness-of-shape, no timing measured
DOCS: none: no behaviour or interface changed
WHY-NOT-CAUGHT: LazyPatterns and HotPathImports caught it, but only on a trunk run; lanes that touched fmguard.py or hooks.py did not run them, so the red reached trunk.
## Measurements
none: lazy compile is correctness-of-shape, no timing measured
## Why not caught
LazyPatterns and HotPathImports caught it, but only on a trunk run; lanes that touched fmguard.py or hooks.py did not run them, so the red reached trunk.
## Lessons
- A class that guards the hook hot path goes red by one slipped `re.compile` or import; new module-level patterns in hook modules should use `lazy` from the start.
