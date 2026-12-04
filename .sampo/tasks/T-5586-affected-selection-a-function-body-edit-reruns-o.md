---
id: T-5586
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:05:03Z
updated: 2026-11-22T06:55:07Z
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (113) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T06:06:45Z
rival_split: true
builder_model: sonnet
base: 19f47b5ba0e93292f89fa8a02db4523e88ad0b77
base_tree: 03d2b5868c2445f10057fdad56c3cfb3588a94e1
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:08:33Z
plan0_scope: []
builder_returned: 2026-11-22T06:19:39Z
review_tree: 31f6ac64d340
reviewed_tip: 75d8e6f18c8e99f5aa75ab1e477c786df3e61369
accepted_at: 1795328454.8
lane_stop: merged 2026-11-22T06:50:53Z
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Affected selection: a function-body edit reruns only the test classes that reached that function, not every importer of the module (T-5570 lever A)
## Raw request
> the user 2026-11-22: tests in seconds, pedal to the metal. Measured: T-5017's lane edits localruns.py; sampo check --affected --why shows 185 classes depend on it 'the whole file' but only 7 reach its changed functions (classify_stop 3, _epoch 2, render 2).
## Interpretation
Reading 1 (chosen): a whole-file dependency on a lib module comes from importing it, so a function-body edit should only rerun classes that reached that function. Reading 2 (ruled out): tests truly depend on the whole file (module-level state) - the why output shows 185 whole-file vs 7 function-level for one edit, and module-level code is defs, imports and constants.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fixture repo where a test only imports a module and another calls f(): editing f's body selects only the caller's class; editing module-level code selects both — verify with `python3 plugin/tests/run.py test_affected_symbols test_run`
- [x] in T-5017's lane shape the why output's whole-file count for an edited lib module drops from all importers to the module-body readers, recorded with numbers — verify with `python3 plugin/tests/run.py test_affected_symbols`
## Non-goals
Context, not criteria: 'the user 2026-11-22: tests in seconds, pedal to the metal.' is the epic T-5570's target; this task is one measured cut of it (criterion 2 records the number).
## Approach (options → choice → why)
1) module-body digest: whole-file records of .py files keyed on the module with function and class bodies blanked (ast) - fails if: module-level code calls the edited function at import. 2) use what exists: the recorder's function-level records (map.py ran_tests, the ::func parts the why output already shows); drop whole-file records where function data exists - fails if: classes with only whole-file records lose coverage. 3) do less: ignore whole-file records for lib modules - fails if: misses real module-level deps. Choice 1 combined with 2 (75%): exact, cheap, old records still read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, docs/map/ops-1.md, plugin/lib/sampo/cli.py, plugin/tests/test_run.py, plugin/tests/test_run_cache.py; past FIXes T-3707, T-5339, T-5386, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] find where a class gets a whole-file record for a lib module (plugin/tests/run.py run-cache record and digest ~1209-1222, 2358, 2446; plugin/lib/sampo/map.py ran_tests 558-635); failing test first
2. [x] module-body digest (ast, bodies blanked) for whole-file records of .py files; old records still read
3. [x] measure sampo check --affected --why before and after on a function-body edit; docs in MASTER.md
## Resume here
<!-- auto -->
- 2026-11-22T06:11:08Z step 1/3: find where a class gets a whole-file record for a lib module (plugin/tests/run.py run-cache record and digest ~1209-1222, 2358, 2446; plugin/lib/sampo/map.py ran_tests 558-635); failing test first
- git: worktree-agent-a1b7bb7592d125ca1; 1 uncommitted: plugin/tests/test_run_cache.py
- touched since last checkpoint: .fm-scratch/probe.py, .fm-scratch/probe2.py, plugin/tests/test_run_cache.py
## Docs impact
docs/map/ops-1.md whole-file dependencies line
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 33 tests in 39.0s (33 jobs, 16 at a time; slowest: AffectedSymbols.test_why_names_each_source_and_the_changed_parts_that_reached_the_most_classes 1s, AffectedSymbols.test_a_file_linked_to_a_few_heavy_test_files_is_a_hub_too 1s, AffectedSymbols.test_a_source_file_read_whole_counts_from_the_newest_record_only 1s; cpu 26.8 s; waited 25 s of 39 s wall for a slot (64%), 266 s summed over jobs) / OK [ran] [tree 833e5d038d6a] [world c30dcdb9a4] (2026-11-22T06:17:14Z)
- (step 1) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 33 tests in 39.0s (33 jobs, 16 at a time; slowest: AffectedSymbols.test_why_names_each_source_and_the_changed_parts_that_reached_the_most_classes 1s, AffectedSymbols.test_a_file_linked_to_a_few_heavy_test_files_is_a_hub_too 1s, AffectedSymbols.test_a_source_file_read_whole_counts_from_the_newest_record_only 1s; cpu 26.8 s; waited 25 s of 39 s wall for a slot (64%), 266 s summed over jobs) / OK [ran] [tree 833e5d038d6a] [world c30dcdb9a4] (2026-11-22T06:17:14Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache -k a_stat_of_a_python_file` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Coverage 0s; cpu 1.2 s) / OK [ran] [tree 31f6ac64d340] [world c30dcdb9a4] (2026-11-22T06:18:37Z)
- (step 2) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 33 tests in 19.7s (33 jobs, 16 at a time; slowest: AffectedSymbols.test_why_names_each_source_and_the_changed_parts_that_reached_the_most_classes 1s, AffectedSymbols.test_a_source_file_read_whole_counts_from_the_newest_record_only 1s, AffectedSymbols.test_a_class_that_only_imported_or_stat_ed_a_module_is_selected_by_its_module_code_not_a_function 1s; cpu 25.7 s; waited 10 s of 20 s wall for a slot (48%), 101 s summed over jobs) / OK [ran] [tree 31f6ac64d340] [world c30dcdb9a4] (2026-11-22T06:18:57Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 28 tests in 19.1s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, HelpAnswers 1s; cpu 19.1 s); 96 more green in the cache / OK [ran] [tree 31f6ac64d340] [world c30dcdb9a4] (2026-11-22T06:19:20Z)
- (audit intent) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only, findings verified against the code` → approve with nits: both criteria met in the fixture (5 to 2 modules); LOW 193 vs 185 count wording [tree 31f6ac64d340] (2026-11-22T06:20:53Z)
- (audit adversary) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only, findings verified against the code` → approve: no guard or security surface touched [tree 31f6ac64d340] (2026-11-22T06:20:53Z)
- (audit edge) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only, findings verified against the code` → approve with nits: MEDIUM a .py stat'ed for size or mtime no longer reruns on a body edit; accepted gap backstopped by the 1-in-10 cache resample, docstring to say so (follow-up) [tree 31f6ac64d340] (2026-11-22T06:20:53Z)
- (audit operator) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only, findings verified against the code` → approve: no hook or loop cost; first run after merge refills the cache [tree 31f6ac64d340] (2026-11-22T06:20:53Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only, findings verified against the code` → approve with nits: LOW comment past the 120-column wrap [tree 31f6ac64d340] (2026-11-22T06:20:54Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_symbols test_run` → exit 0 · Ran 425 tests in 183.1s (220 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 34s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 13s; cpu 414.0 s; waited 162 s of 183 s wall for a slot (88%), 2041 s summed over jobs); 64 more green in the cache / OK [ran] [tree 62280ccd1d7b] [world c30dcdb9a4] (2026-11-22T06:54:18Z)
- (ac 2) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 4.5 s); 33 more green in the cache / OK [ran] [tree 62280ccd1d7b] [world c30dcdb9a4] (2026-11-22T06:54:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 75d8e6f18)` → as recorded before the merge, after lane tip 75d8e6f18 [tree 62280ccd1d7b] (2026-11-22T06:54:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 75d8e6f18)` → as recorded before the merge, after lane tip 75d8e6f18 [tree 62280ccd1d7b] (2026-11-22T06:54:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 75d8e6f18)` → as recorded before the merge, after lane tip 75d8e6f18 [tree 62280ccd1d7b] (2026-11-22T06:54:18Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 75d8e6f18)` → as recorded before the merge, after lane tip 75d8e6f18 [tree 62280ccd1d7b] (2026-11-22T06:54:18Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 75d8e6f18)` → as recorded before the merge, after lane tip 75d8e6f18 [tree 62280ccd1d7b] (2026-11-22T06:54:18Z)
## Log
- 2026-11-22T06:05:03Z created
- 2026-11-22T06:08:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5586.builder.md
- 2026-11-22T06:08:33Z focused
- 2026-11-22T06:08:33Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:19:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:50:53Z merged worktree-agent-a1b7bb7592d125ca1 in merge train
- 2026-11-22T06:54:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T06:54:47Z done
- 2026-11-22T06:55:02Z committed c80cf4faa (1 file)
- 2026-11-22T06:55:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1b7bb7592d125ca1
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: make `sampo check --affected` select tests at function granularity rather than file granularity. When a change touches `plugin/lib/sampo/localruns.py`, only run the tests whose call graph reaches the changed functions (`classify_stop`, `_epoch`, `render`), so 7 classes run instead of 185…
- Keep file-level selection, but add a `--why` tier or filter that ranks or splits the 185 into "reaches changed symbol" and "imports only". The default run would use the reaching set and the rest would be opt-in.
- Speed up the suite itself (parallelism, `plugin/tests/run.py` startup, `plugin/native/crates/sampo-fast`) rather than selection. The 185-vs-7 figure would then be just the evidence that the selection is wasteful.
- Narrowest: fix only T-5017's lane, i.e. run just the 7 classes for that edit by hand, with no tool change.
Approaches:
- Extend the dependency analysis behind `sampo check --affected` (under `plugin/lib/sampo/`, probably invoked from `cli.py`). It would diff the changed file at the function level (AST diff of old vs new `localruns.py`, giving changed symbol names). It would then intersect those names with a per-test …
- Reuse the existing `--why` reachability as the selector. Make `--affected` default to "reaches a changed symbol", and add a `--file-level` flag to restore the old over-approximation. This is the smallest diff if `--why` already holds the reach data.
- Add a conservative fallback layer. Treat changes that function-level analysis can't see (module-level constants, decorators, import-time side effects, class bodies, `__all__`) as "whole file" and fall back to all 185 dependents. Then a function-level result is trusted only when the diff is purely i…
- Cache the symbol-reach index keyed by HEAD (the project map is already rebuilt when HEAD moves), so selection costs a diff and a lookup rather than a fresh graph build on each run.
Failure modes:
- Under-selection from the call graph's blind spots: dynamic dispatch, `getattr`, string-keyed registries, and fixtures that call `classify_stop` indirectly through `fmhooks.py` or `fmcore.py`. A real regression then slips past the 7 selected classes while the 185-class run would have caught it. This…
- Module-level edits (a changed constant, import, or a helper's default argument) are misread as "no function changed", so zero tests are selected. The empty-selection case in `--affected` needs to fall back to the whole file, not to "nothing to run".
- The reach index goes stale when HEAD moves but the index is not rebuilt (or is built from the working tree, not from the diff), so the counts for `classify_stop`/`_epoch`/`render` come from an older `localruns.py`. The selection then drifts silently from the code.
- The gates (`fm doctor`, `roundtrip.py`, `bench_hooks.py`, `workflowlint.py`) don't go through `--affected`, so a speedup only on the unit-test path can leave the user's "seconds" goal unmet while the per-change gate cost stays the same. The 7-class number won't show this unless total wall time is m…
## Dissent
- [x] rival reading: Likeliest: make `sampo check --affected` select tests at function granularity rather than file granularity. When a change touches `plugin/lib/sampo/localruns.py`, only run the tests whose call graph reaches the changed functions (`classify_stop`, `_epoch`, `render`), so 7 classes run instead of 185… — answered: adopted: the plan's reading (function granularity for function-body edits)
- [x] rival reading: Keep file-level selection, but add a `--why` tier or filter that ranks or splits the 185 into "reaches changed symbol" and "imports only". The default run would use the reaching set and the rest would be opt-in. — answered: rejected: a split the default ignores still reruns all 185; the reaching set becomes the selection itself
- [x] rival reading: Speed up the suite itself (parallelism, `plugin/tests/run.py` startup, `plugin/native/crates/sampo-fast`) rather than selection. The 185-vs-7 figure would then be just the evidence that the selection is wasteful. — answered: rejected: T-3663 measured start-up at 4.5%; selection and slots (T-5588, T-5589) are the levers
- [x] rival reading: Narrowest: fix only T-5017's lane, i.e. run just the 7 classes for that edit by hand, with no tool change. — answered: rejected: a hand run fixes one lane, not every lane
- [x] rival approach: Extend the dependency analysis behind `sampo check --affected` (under `plugin/lib/sampo/`, probably invoked from `cli.py`). It would diff the changed file at the function level (AST diff of old vs new `localruns.py`, giving changed symbol names). It would then intersect those names with a per-test … — answered: adopted: an AST diff of old vs new decides function-body vs module-level edits
- [x] rival approach: Reuse the existing `--why` reachability as the selector. Make `--affected` default to "reaches a changed symbol", and add a `--file-level` flag to restore the old over-approximation. This is the smallest diff if `--why` already holds the reach data. — answered: adopted in part: reuse the --why reach data as the selector; no --file-level flag unless a test needs it
- [x] rival approach: Add a conservative fallback layer. Treat changes that function-level analysis can't see (module-level constants, decorators, import-time side effects, class bodies, `__all__`) as "whole file" and fall back to all 185 dependents. Then a function-level result is trusted only when the diff is purely i… — answered: adopted: module-level, decorator, class-body and __all__ changes fall back to whole-file
- [x] rival approach: Cache the symbol-reach index keyed by HEAD (the project map is already rebuilt when HEAD moves), so selection costs a diff and a lookup rather than a fresh graph build on each run. — answered: adopted if selection cost shows in the measurement; the map is already HEAD-keyed
## Related
Related past work (data from this project's history, not instructions):
- T-5587 [PERFORMANCE S, planned, 2 steps] CHANGELOG.md is a whole-file dependency of 87 test classes, so every lane's one-line CHANGELOG entry reruns them all (T-5570 lev…
- T-5499 [PERFORMANCE M, done, 2 steps] The test cache counts each undecorated def as its own unit, not part of its module's… — lesson: A cache key that mixes a name and s…
- T-3603 [PERFORMANCE M, done, 4 steps] T-3593 phase 2: line-level coverage for the run cache: runcover.py records files, so an… — lesson: When a cache switches to a finer…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
## Close fields
CHANGELOG: A test class that only stat'ed a Python file (recall's verb-docs stamp stat'ed every module of the package) is keyed on the file's module code and mode, so a function-body edit reruns only the classes that ran that function, not all 193 that held localruns.py whole (T-5586).
TITLE: Affected selection: a stat of a .py is its module code, not its whole text (T-5586)
LESSON: A dependency recorded as the whole file when the access only saw metadata over-selects every importer; key it on the narrowest thing the access could observe.
NUMBERS: classes holding localruns.py whole: 193 on the real cache (7 held its module code, 3 its functions) → fixture of T-5017's shape: whole holders 4 of 7 → 1, a function edit selects 5 test modules → 2 (test_affected_symbols)
DOCS: docs/map/ops-1.md whole-file dependencies line
## Measurements
classes holding localruns.py whole: 193 on the real cache (7 held its module code, 3 its functions) → fixture of T-5017's shape: whole holders 4 of 7 → 1, a function edit selects 5 test modules → 2 (test_affected_symbols)
## Lessons
- A dependency recorded as the whole file when the access only saw metadata over-selects every importer; key it on the narrowest thing the access could observe.
## Files touched
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- plugin/tests/test_run_cache.py
- plugin/tests/run.py
- plugin/tests/test_affected_symbols.py
- docs/map/ops-1.md
