---
id: T-7188
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T06:18:44Z
updated: 2026-11-27T10:44:38Z
asked: derived
base: 8a508563796c7cb77b671bc540e6641cc6998b90
base_tree: 8af25194d22283c6d2b9298a1e629cda93bbb697
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T08:57:07Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: c93476ce0189
changes_asked: ad7b2c962a67d7389
changes_asked_at: 2026-11-27T09:10:42Z
changes_asked_tree: c93476ce0189
ptier: small
ptier_why: claimed S
verified: strong
reviewed_tip: 4e9e3ed9c328428b620c8e012cdd2e08db52fd18
accepted_tip: 4e9e3ed9c328428b620c8e012cdd2e08db52fd18
accepted_at: 1795775170.4
lane_stop: merged 2026-11-27T10:44:36Z
---
# Runner planning pass sees no source file: it shows the first 1,000 tracked files in git order, here 992 .sampo/archive entries, so Haiku names none (319 'named no tracked file' skips in 12 h; 6-7 of 16 slots idle)
## Raw request
> Runner planning pass sees no source file: it shows the first 1,000 tracked files in git order, here 992 .sampo/archive entries, so Haiku names none (319 'named no tracked file' skips in 12 h; 6-7 of 16 slots idle)
## Interpretation
_plan_prompt cuts git ls-files at PLAN_TOP (1000) before any ranking. In this repo the first 992 entries are .sampo/archive/*, so the prompt lists no plugin/ file and _written_plan finds no known scope. Any repo with a big archive, vendor or docs tree sorted first starves the same way.
## Assumptions (confidence)
## Acceptance criteria
- [x] a planning prompt in a repo whose first 1,200 tracked files are .sampo/archive entries lists src/widget.py for a task titled 'Fix the widget parser' — verify with `python3 plugin/tests/run.py test_serve`
- [x] test_serve passes whole — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
Rank tracked before the PLAN_TOP cut, in plain Python, no model call: (1) files whose path tokens share a word (3+ chars, lowercased, split on / . _ -) with any head's title; (2) files not under a dot-directory and not under archive/vendor/node_modules-like trees; (3) the rest. Stable within each rank. Keep PLAN_TOP. Same ranking for plan_head and plan_heads.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_serve.py: a repo with 1,200 tracked .sampo/archive/*.md plus src/widget.py; _plan_prompt (or plan_heads with a recording ask) for 'Fix the widget parser' names src/widget.py
2. [x] rank tracked files before the cut in serve.py (title-word overlap first, then outside dot/archive trees); test green
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k PlanPromptRanks` → ✗ exit 1 · Ran 2 tests in 8.4s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt 0s, PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches 0s; cpu 6.6 s) / FAILED (2 classes: test_serve.PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt, test_serve.PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches) (start tree + this task's tests) [ran] [tree f172dea13a3f] [world c30dcdb9a4] (2026-11-27T08:59:50Z)
- `python3 plugin/tests/run.py test_serve -k PlanPromptRanks` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt 0s, PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches 0s; cpu 1.6 s) / OK [ran] [tree f172dea13a3f] [world c30dcdb9a4] (2026-11-27T08:59:50Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanPromptRanks` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches 0s, PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt 0s; cpu 1.7 s) / OK [ran] [tree f172dea13a3f] [world c30dcdb9a4] (2026-11-27T09:00:28Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 75 tests in 68.3s (48 jobs, 16 at a time; slowest: Run 25s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, RefusedStartBlocks.test_a_refused_lane_start_blocks_each_task_with_its_reason_and_never_trips_the_breaker 4s; cpu 81.1 s; waited 46 s of 68 s wall for a slot (67%), 472 s summed over jobs); 3 more green in the cache / FAILED (2 classes: test_serve.DeadEndResume, test_serve.PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends) [ran] [tree f172dea13a3f] [world c30dcdb9a4] (2026-11-27T09:01:43Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 58 tests in 74.1s (25 jobs, 16 at a time; slowest: Run 31s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, PlanGate 6s; cpu 79.0 s; waited 22 s of 74 s wall for a slot (30%), 245 s summed over jobs); 20 more green in the cache / OK [ran] [tree c93476ce0189] [world c30dcdb9a4] (2026-11-27T09:07:55Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 80 tests in 36.9s (54 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, Run.test_stall_usd_resets_on_each_close 4s, RefusedStartBlocks.test_a_refused_lane_start_blocks_each_task_with_its_reason_and_never_trips_the_breaker 4s; cpu 79.4 s; waited 22 s of 37 s wall for a slot (61%), 203 s summed over jobs) / OK [ran] [tree e4ed66c61da9] [world c30dcdb9a4] (2026-11-27T09:17:26Z)
- `python3 plugin/tests/run.py test_serve -k PlanPromptRanks` → ✗ exit 1 · Ran 4 tests in 9.7s (4 jobs, 16 at a time; slowest: PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches 0s, P … lasses: test_serve.PlanHeads.test_PlanPromptRanks_a_big_docs_tree_matching_the_title_better_never_crowds_out_the_source_file, test_serve.PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt, test_serve.PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches, test_serve.PlanHeads.test_PlanPromptRanks_a_long_dot_free_word_in_a_brief_is_scanned_in_linear_time) (start tree + this task's tests) [ran] [tree e4ed66c61da9] [world c30dcdb9a4] (2026-11-27T09:17:52Z)
- `python3 plugin/tests/run.py test_serve -k PlanPromptRanks` → exit 0 · Ran 4 tests in 2.3s (4 jobs, 16 at a time; slowest: PlanHeads.test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches 0s, PlanHeads.test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt 0s, PlanHeads.test_PlanPromptRanks_a_big_docs_tree_matching_the_title_better_never_crowds_out_the_source_file 0s; cpu 2.0 s) / OK [ran] [tree e4ed66c61da9] [world c30dcdb9a4] (2026-11-27T09:17:52Z)
- (ac 1) `python3 plugin/tests/run.py test_serve` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:17:26Z [ran] [tree e4ed66c61da9] [world c30dcdb9a4] (2026-11-27T09:18:42Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:17:26Z [ran] [tree e4ed66c61da9] [world c30dcdb9a4] (2026-11-27T09:18:42Z)
- (audit intent) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276` → a 1200-file docs tree matching the title better no longer hides src/widget.py: top-level directories take turns within a rank (test red then green) [tree e4ed66c61da9] (2026-11-27T09:18:42Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276` → a 30,000-character dot-free token scanned in ms, not 7 s: the path pattern starts only at a token boundary (test red then green) [tree e4ed66c61da9] (2026-11-27T09:18:42Z)
- (audit edge) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276` → empty tracked list, stop-word-only title, root files (own group) and named files (rank 0, never interleaved) read; test_serve 80 green [tree e4ed66c61da9] (2026-11-27T09:18:42Z)
- (audit self) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276` → no findings [tree e4ed66c61da9] (2026-11-27T09:18:42Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 46 tests in 32.2s (42 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, Run.test_stall_usd_resets_on_each_close 5s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s; cpu 68.3 s; waited 16 s of 32 s wall for a slot (49%), 122 s summed over jobs); 34 more green in the cache / OK [ran] [tree d5c40055d9f3] [world c30dcdb9a4] (2026-11-27T09:30:31Z)
- (audit intent) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → a 1200-file docs tree matching the title better no longer hides src/widget.py: top-level directories take turns within a rank (test red then green) [tree d5c40055d9f3] (2026-11-27T09:30:31Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → a 30,000-character dot-free token scanned in ms, not 7 s: the path pattern starts only at a token boundary (test red then green) [tree d5c40055d9f3] (2026-11-27T09:30:31Z)
- (audit edge) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → empty tracked list, stop-word-only title, root files (own group) and named files (rank 0, never interleaved) read; test_serve 80 green, test_measure 32 green [tree d5c40055d9f3] (2026-11-27T09:30:31Z)
- (audit self) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → no findings [tree d5c40055d9f3] (2026-11-27T09:30:31Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:30:31Z [ran] [tree d5c40055d9f3] [world c30dcdb9a4] (2026-11-27T09:41:31Z)
- (audit intent) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → a 1200-file docs tree matching the title better no longer hides src/widget.py: top-level directories take turns within a rank (test red then green) [tree d5c40055d9f3] (2026-11-27T09:41:31Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → a 30,000-character dot-free token scanned in ms, not 7 s: the path pattern starts only at a token boundary (test red then green) [tree d5c40055d9f3] (2026-11-27T09:41:31Z)
- (audit edge) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → empty tracked list, stop-word-only title, root files (own group) and named files (rank 0, never interleaved) read; test_serve 80 green, test_measure 32 green [tree d5c40055d9f3] (2026-11-27T09:41:31Z)
- (audit self) `one fm-reviewer pass (intent, adversary) on the diff; its HIGH (big non-archive tree fills the cut) and MEDIUM (quadratic path regex) fixed test-first, proved red on the start tree and green now; folded hunks kept with a logged scope reason; batch word-union filed as T-7276; trunk reds met at close (test_measure hygiene line, CpuPerLane fixture) fixed in-lane` → no findings [tree d5c40055d9f3] (2026-11-27T09:41:31Z)
- (audit intent) `read git diff foreman/build...T-7188 (4 files): linear path regex, PLAN_SKIP_DIRS ranked last, _turns round-robin by top dir, tests in test_serve/test_measure` → matches T-7188's criteria; the merge resolution keeps T-7148's PLAN_SKIP and lane_gap naming [tree c3ab6e098cc3] (2026-11-27T10:26:07Z)
- (audit edge) `regex lookbehind anchors a match at a token start so a dot-free 30 KB token scans once; backticked and path:line forms still match; empty tracked list returns []` → no finding; lane tests 147 ran, only the two trunk reds failed (UndefinedNames now fixed by T-7286) [tree c3ab6e098cc3] (2026-11-27T10:26:08Z)
## Log
- 2026-11-27T06:18:44Z created
- 2026-11-27T06:18:47Z set priority=urgent
- 2026-11-27T08:56:57Z lane: ~/.claude/foreman.lanes/T-7188 on foreman/T-7188
- 2026-11-27T08:57:07Z focused
- 2026-11-27T08:57:07Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T09:06:23Z steer: folded T-7259 (pool skips a gapped head under --parallel without serve) and T-7203 (resume reason keeps apostrophes): both pre-existing reds in test_serve block this task's 'test_serve passes whole' criterion; same files
- 2026-11-27T09:18:15Z scope: serve.py _prompt and cmd_run hunks fold T-7259 and T-7203: AC2 (test_serve whole) is red without them
- 2026-11-27T09:22:39Z scope: plugin/tests/test_measure.py line 646: trunk red (T-5736) under test_suite_hygiene.ConfigDir refused this close; one-line fix
- 2026-11-27T09:29:49Z scope: plugin/tests/test_measure.py CpuPerLane fixture also fixed (records named for their run's end; gain test measures the day after landing): trunk red since T-5736's review, and test_measure is linked to this lane's change, so the close needs it green
- 2026-11-27T09:41:33Z affected tests waived: the 8 failing linked tests (test_hooks Stop leads x6, SessionStart room cut, StartRefusedPlanVerbs plan --file) fail identically on foreman/build 81bedeeaf: a trunk red, filed as T-7279; test_serve, t
- 2026-11-27T09:41:37Z done
- 2026-11-27T09:41:45Z committed 67844afaa (1 file)
- 2026-11-27T10:44:36Z merged foreman/T-7188 in merge train
- 2026-11-27T10:44:38Z lane removed: ~/.claude/foreman.lanes/T-7188
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- T-6851 [PERFORMANCE M, done, 2 steps] Batch: Runner starves on unplanned work: sampo…; Bottleneck sentinel. The runner records… — lesson: a skip is only safe after a che…
- T-7054 [FEATURE M, done, 4 steps] Sampo run plans only one unscoped head per pool pass (plan_head, one Haiku call), so… — lesson: A batched model reply needs per-entry p…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Why not caught
no test fed the planning prompt a repo whose tracked list git orders with a big tree first; the PlanPromptRanks tests now do, for archive and non-archive trees
## Lessons
- A ranking fix keyed on a fixed list of directory names fails for the next big tree with another name: cap the share any one tree can take, not the names
## Plan gaps
- failed first: step 2 rank tracked files before the cut in serve.py (title-word overlap first, then outside dot/archive t…
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_measure.py
- plugin/tests/test_serve.py
## Close fields
CHANGELOG: The runner's planning pass now sees each queued task's own files: the file list it reads is ranked (named files, then title-word matches, top-level directories taking turns), so a big archive or docs tree no longer hides the source and ~190 tasks stop being skipped as 'no scope' (T-7188).
