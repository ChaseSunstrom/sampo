---
id: T-4269
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-11T12:25:39Z
updated: 2026-11-14T18:11:33Z
inferred_deps: [T-4266]
inferred_why: T-4266: named in its request
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-14T14:54:17Z
plan0_scope: []
builder_returned: 2026-11-14T15:05:36Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: 02c988a8d4cf6bd9b12a345de4f045c5cec7b4c2
---
# Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
## Raw request
> Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
## Interpretation
Reading 1 (taken): when a run selects a class that the records of part B (T-4268) show red on the same inputs within the last 60 minutes, that class runs first, and the moment it is red again the run prints 'known red again: <class>.<test>: <first line>' to stderr, so a train or a person learns the verdict in seconds, while the run still finishes as today. Nothing is ever skipped or failed from a record alone (a flaky red must not block). Reading 2 (ruled out): fail the run from the record without running; ruled out because one flaky failure would then park every later lane.
Measured 2026-11-11 on this machine (16 CPUs, load 30-50 all night): one `sampo check --affected` in a lane ran 6758 tests in 1846 s of wall clock with 4020 s of CPU and 22016 s summed waiting for a slot; a land's train gate took 15-25 min each; an ambient run at nice 0 ran the same classes on the same tree as that check at the same time (T-4259); two lanes left their trains and the reason was learnt only by running their tests again by hand.
Map of the mechanics (read first; file:line, verified 2026-11-11): result cache plugin/tests/run.py:357-380, 552-555, 791-832, 1245-1263, 1316-1349 (one JSON per repo under ~/.cache/sampo/run-cache/<sha1(git-common-dir)>.json, shared by every worktree; key per class = digest of the paths it read when green; only whole green classes are kept); slots run.py:79-287, 1302-1304; failure output run.py:1369-1398 (stderr only, no record); per-class times run.py:314-337 (a file in the temp dir, one per tree, lost on reboot, a new lane starts with none); callers that start multi-class runs: train gate train.py:504, train _probe 232-246, _base_red 111-116, ship release.py:533-726, sampo check cli.py:5556, check --affected cli.py:6447, ambient ambient.py:72-83 (no nice), lanes._verify lanes.py:2302.
Depends on part B (T-4268): start only when its record format is on the build branch (read its docstring; do not invent a second format).
A complete version has:
- the inputs identity of a failing class is stored in its record (the digest of the paths it read in that run, the same digest the green cache uses); a class is 'known red' when the newest record naming it red has the digest the current tree gives and is under 60 minutes old (SAMPO_KNOWN_RED_MIN).
- known-red classes go to the front of the job order, ahead of the longest-first order; the line 'known red on these inputs (recorded N min ago): running first: <classes>' is printed once at the start.
- the early verdict line when one fails again; when one passes instead, the line 'was red, now green on the same inputs: <class> (flaky?)' and a count in the summary.
- the train's gate (plugin/lib/sampo/train.py, where it reads a red gate's output to decide what to bisect): read the early verdict from the run's record instead of a second run where one is made only to list the failing classes; leave every run that decides something (a probe on a different tree) alone, and say in the commit which re-runs were removed and which stay, with their line numbers.
- tests in plugin/tests/test_run_record.py: a class red on unchanged inputs runs first and its verdict line precedes any other class's output; after the file it read changes it is not known red; a record older than the window is ignored; red-then-green prints the flaky line and exits 0.
- MASTER.md: one sentence.
## Assumptions (confidence)
## Acceptance criteria
- [x] a class recorded red on unchanged inputs is the first to run and the run names it before the rest — verify with `python3 plugin/tests/run.py test_run_record -k known_red_first`
- [x] a class recorded red on unchanged inputs is the first to run and the run names it before the rest — verify with `python3 plugin/tests/run.py test_run_record -k known_red_first`
- [x] changed inputs or an old record: not known red; red then green says flaky and exits 0 — verify with `python3 plugin/tests/run.py test_run_record -k not_known flaky`
- [x] the runner's and the train's suites stay green — verify with `python3 plugin/tests/run.py test_run test_run_cache test_run_record test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) Order by known red and print the verdict early; never skip; fails if: the failing class is slow (then the verdict is as late as that class, still earlier than the end).
2) Skip known-red classes and fail at once; fails if: a flaky test parks lanes that are fine.
3) use what exists: part B's record and --last, run.py's job ordering by times, the train's _why_red; likely outcome: choice 1.
4) do less: only print the known-red list; fails if: the red class still runs last.
Choice: 1 on 3 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_run.py, plugin/tests/test_lane_land.py, CHANGELOG.md, docs/map/files-lib-3.md; past FIXes T-2430, T-2532, T-2610, T-2616, T-2624.
## Execution prompt
## Steps
1. [x] red tests
2. [x] red tests in plugin/tests/test_run_record.py
3. [x] the digest in the record, the order and the two lines in plugin/tests/run.py
4. [x] the train reads the record where it re-ran only to list failures
5. [x] MASTER.md sentence; the runner's and train's suites and the affected check once
## Resume here
<!-- auto -->
- 2026-11-14T14:59:52Z step 3/5: the digest in the record, the order and the two lines in plugin/tests/run.py
- git: worktree-agent-a18ce62d5148420b5; 2 uncommitted: plugin/tests/run.py, plugin/tests/test_run_record.py
- touched since last checkpoint: plugin/tests/test_run_record.py, plugin/tests/run.py
## Docs impact
MASTER.md (Known red first), docs/map/ops-1.md line 18
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_record -k known_red_first` → ✗ exit 1 · Ran 2 tests in 47.6s (1 jobs, 8 at a time; slowest: KnownRed 23s; cpu 2.3 s) / FAILED (1 classes: test_run_record.KnownRed) [ran] [tree 8d4e058e03c5] [world c30dcdb9a4] (2026-11-14T14:58:35Z)
- (step 2) `python3 plugin/tests/run.py test_run_record -k not_known flaky` → exit 0 · Ran 3 tests in 6.9s (1 jobs, 8 at a time; slowest: KnownRed 5s; cpu 3.4 s) / OK [ran] [tree 638d9d8b6681] [world c30dcdb9a4] (2026-11-14T15:01:04Z)
- (step 3) `python3 plugin/tests/run.py test_run_record -k known_red_first` → exit 0 · Ran 2 tests in 4.8s (1 jobs, 8 at a time; slowest: KnownRed 3s; cpu 2.4 s) / OK [ran] [tree 638d9d8b6681] [world c30dcdb9a4] (2026-11-14T15:01:10Z)
- (step 4) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 17 tests in 8.5s (17 jobs, 8 at a time; slowest: AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 3s, AffectedGate.test_two_independent_culprits_go_from_one_red_run 3s, AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_gate 3s; cpu 23.1 s); 30 more green in the cache / OK [ran] [tree c75e2f32c8ed] [world c30dcdb9a4] (2026-11-14T15:05:02Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_run test_run_record test_run_cache` → exit 0 · Ran 154 tests in 18.8s (68 jobs, 8 at a time; slowest: Looking 7s, Hang 5s, Ship 4s; cpu 52.9 s); 285 more green in the cache / OK [ran] [tree c75e2f32c8ed] [world c30dcdb9a4] (2026-11-14T15:05:21Z)
- (audit self) `lane diff read from the main checkout: run.py records what each red class read and its digest (at most 10 classes, 1500 paths), a later run on the same inputs within 60 minutes sorts those jobs first (stable, none dropped) and says 'known red again' the moment one fails; a class green on the same inputs is said flaky and marked cleared; -k, slot runs and the cache switch turn it off` → pass: proved; test_run, test_run_cache, test_run_record and test_lane_train 357 tests OK in the lane [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (audit intent) `asked: the known-red class first and its verdict at once, changed inputs or an old record not trusted, flaky said with exit 0, and no train rerun that only lists failures (none exists: each remaining rerun decides something, listed in the report)` → pass [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (audit edge) `an unreadable or half-written record only costs the order; the exit code follows results alone; on a host with no coverage venv nothing is recorded and the feature does nothing (builder's stated weakest link)` → pass with that limit recorded [tree 6e84c416fbd3] (2026-11-14T15:10:13Z)
- (ac 1) `python3 plugin/tests/run.py test_run_record -k known_red_first` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 8 at a time; slowest: KnownRed.test_known_red_first_never_skips_a_class_and_the_switch_turns_it_off 2s, KnownRed.test_known_red_first_names_the_verdict_before_the_rest_runs 2s; cpu 2.6 s) / OK [ran] [tree 9a748747e1a0] [world c30dcdb9a4] (2026-11-14T17:42:00Z)
- (ac 2) `python3 plugin/tests/run.py test_run_record -k known_red_first` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 8 at a time; slowest: KnownRed.test_known_red_first_never_skips_a_class_and_the_switch_turns_it_off 2s, KnownRed.test_known_red_first_names_the_verdict_before_the_rest_runs 2s; cpu 2.6 s) / OK [ran] [tree 9a748747e1a0] [world c30dcdb9a4] (2026-11-14T17:42:00Z)
- (ac 3) `python3 plugin/tests/run.py test_run_record -k not_known flaky` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 8 at a time; slowest: KnownRed.test_not_known_red_once_the_record_is_older_than_the_window_so_no_flaky_line 2s, KnownRed.test_red_then_green_on_the_same_inputs_says_flaky_exits_0_and_is_not_known_red_after 2s, KnownRed.test_not_known_red_after_its_inputs_changed_so_no_flaky_line_and_no_early_verdict 2s; cpu 3.6 s) / OK [ran] [tree 9a748747e1a0] [world c30dcdb9a4] (2026-11-14T17:42:00Z)
- (ac 4) `python3 plugin/tests/run.py test_run test_run_cache test_run_record test_lane_train` → exit 0 · Ran 133 tests in 48.9s (72 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s, Recorder 9s, Ship 5s; cpu 80.1 s; waited 20 s of 49 s wall for a slot (42%), 92 s summed over jobs); 393 more green in the cache / OK [ran] [tree 9a748747e1a0] [world c30dcdb9a4] (2026-11-14T17:42:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 169d65743)` → as recorded before the merge, after lane tip 169d65743 [tree 9a748747e1a0] (2026-11-14T17:42:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 169d65743)` → as recorded before the merge, after lane tip 169d65743 [tree 9a748747e1a0] (2026-11-14T17:42:00Z)
## Log
- 2026-11-11T12:25:39Z created
- 2026-11-14T14:53:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4269.builder.md
- 2026-11-14T14:54:17Z focused
- 2026-11-14T14:54:17Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-14T15:05:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T15:17:06Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names plugin/tests/run.py
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×19, debug-test ×7; reword the description or retire it
    WARN  state size           foreman-4a056f 6470 MB (most in exam: 5482 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             115 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1517 (verb:evolve, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in config-c6930b, foreman-desktop-d33873, foreman-improve-20260927-4cffe6, gitter-588bc6, jarvis-fa4d9b, 4 left out: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 178k over 8413 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 58 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          727 unreleased CHANGELOG entries, 12 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  disk                 5 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: lane build output (1 target folder, shared) 8.7 GB, lane build output (10 target folders) 3.8 GB, no-task lane merge70 428.0 MB, done lane T-0663 15.4 MB, done lane T-0662 15.4 MB, 17 left out (sampo tidy --apply removes the lanes); builder worktrees: foreman 41, volt 18, kith 4 (git worktree list; fm lane rm the merged ones)
    
    fm doctor: FAILED (64 pass, 15 warn, 1 fail)
- 2026-11-14T17:33:48Z merged worktree-agent-a18ce62d5148420b5 in merge train
- 2026-11-14T17:42:48Z done
- 2026-11-14T17:42:57Z committed cfdfbf6fe (1 file)
- 2026-11-14T17:43:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a18ce62d5148420b5
- 2026-11-14T18:11:33Z verified: the full suite is green on 35dda7d2e, which contains 02c988a8d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- T-4266 [PERFORMANCE XL, planned, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3)
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 4–5 steps
## Close fields
CHANGELOG: A test class recorded red on the same inputs now runs first and is named the moment it fails again, and one that turns green says "was red, now green on the same inputs (flaky?)" (T-4269)
TITLE: Known red first: a class red on the same inputs runs first and is named at once (T-4269)
LESSON: A verdict that depends only on inputs already recorded can be said before the run, so schedule by what the record already knows instead of by length alone.
NUMBERS: seconds to the red verdict in the fixture: 23 → under 5 (run.py test_run_record KnownRed, before vs after)
DOCS: MASTER.md (Known red first), docs/map/ops-1.md line 18
## Measurements
seconds to the red verdict in the fixture: 23 → under 5 (run.py test_run_record KnownRed, before vs after)
## Lessons
- A verdict that depends only on inputs already recorded can be said before the run, so schedule by what the record already knows instead of by length alone.
## Plan gaps
- failed first: step 1 red tests
## Files touched
- plugin/tests/test_run_record.py
- plugin/tests/run.py
- docs/map/ops-1.md
- MASTER.md
