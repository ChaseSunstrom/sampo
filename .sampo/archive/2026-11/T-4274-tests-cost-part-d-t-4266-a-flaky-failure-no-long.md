---
id: T-4274
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T13:17:59Z
updated: 2026-11-11T16:05:32Z
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T13:19:40Z
plan0_scope: []
lane_stop: merged 2026-11-11T15:49:06Z
lane_stop_tip: 2abbb67c4dbfc70731ba1fc2316e760835771cf7
verified: strong
lane_verified: 60c077fb3d5b381979a025dd1860cb6ce5a4bada
---
# Tests cost part D (T-4266): a flaky failure no longer empties the test cache; a cached-green class that fails runs once more before the cache is blamed, and a drop leaves a record
## Raw request
> Tests cost part D (T-4266): a flaky failure no longer empties the test cache; a cached-green class that fails runs once more before the cache is blamed, and a drop leaves a record
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a drawn class that fails once and passes again keeps the cache, counts as green and is named a flake; one that fails twice drops it as before — verify with `python3 plugin/tests/run.py test_run_cache -k flake`
- [x] the flake or the drop is appended to the run-cache's events file with the class and the load — verify with `python3 plugin/tests/run.py test_run_cache -k events`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_run_cache.py, then the rerun before drop_cache in run.py main()
## Resume here
## Docs impact
docs/map/ops-1.md (the test cache bullet)
## Verification evidence
- `python3 plugin/tests/run.py test_run_cache -k flake -k events` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: Main 0s; cpu 2.3 s) / FAILED (1 classes: test_run_cache.Main) (start tree + this task's tests) [ran] [tree 288081355cc1] [world c30dcdb9a4] (2026-11-11T13:21:16Z)
- `python3 plugin/tests/run.py test_run_cache -k flake -k events` → exit 0 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: Main 0s; cpu 1.9 s) / OK [ran] [tree 288081355cc1] [world c30dcdb9a4] (2026-11-11T13:21:16Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache -k flake` → exit 0 · Ran 3 tests in 0.7s (1 jobs, 16 at a time; slowest: Main 0s; cpu 0.5 s) / OK [ran] [tree 288081355cc1] [world c30dcdb9a4] (2026-11-11T13:21:17Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache -k events` → exit 0 · Ran 3 tests in 0.7s (1 jobs, 16 at a time; slowest: Main 0s; cpu 0.5 s) / OK [ran] [tree 288081355cc1] [world c30dcdb9a4] (2026-11-11T13:21:18Z)
- (audit edge) `tests for a rerun the deadline stopped, a class red twice, an events folder that cannot be written and the file's size cap (test_run_cache -k flake -k events); read the rerun's three outcomes against the filter above it` → no finding: a real missed dependency fails both times, so the drop still happens [tree 288081355cc1] (2026-11-11T13:22:19Z)
- (audit intent) `sampo task prove: red on the start tree, green now; test_run_cache and test_run 213 tests green in the lane` → the cache stands on a flake, is dropped on a confirmed red, and either leaves a record [tree 288081355cc1] (2026-11-11T13:22:20Z)
- (audit maintainer) `read the diff whole: one block before the drop, one small writer, a docs clause` → fits the T-3936 rerun pattern beside it [tree 288081355cc1] (2026-11-11T13:22:22Z)
- (audit maintainer) `re-read the lane after its park (same map line over 2000 characters, carried in by the joined-runs merge): merged that lane's fix, kept this task's sentence on the test cache line; ran sampo doctor and test_run_cache test_run_join in the lane` → no findings: doctor 0 fail, both suites OK on the merged tree [tree 968e26c0dcaf] (2026-11-11T14:01:42Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k flake` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: Main 0s; cpu 0.8 s) / OK [ran] [tree e2a0423e45a2] [world c30dcdb9a4] (2026-11-11T15:50:16Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k events` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: Main 0s; cpu 0.8 s) / OK [ran] [tree e2a0423e45a2] [world c30dcdb9a4] (2026-11-11T15:50:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 786c1e1c5)` → as recorded before the merge, after lane tip 786c1e1c5 [tree e2a0423e45a2] (2026-11-11T15:50:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 786c1e1c5)` → as recorded before the merge, after lane tip 786c1e1c5 [tree e2a0423e45a2] (2026-11-11T15:50:16Z)
## Log
- 2026-11-11T13:17:59Z created
- 2026-11-11T13:19:31Z lane: ~/.claude/foreman.lanes/T-4274 on foreman/T-4274
- 2026-11-11T13:19:40Z focused
- 2026-11-11T13:19:40Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T13:32:50Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 2 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5986 MB (most in exam: 5057 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  fsck                 1 stale lock: fm fsck lists them (--fix removes only the stale locks)
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             74 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 168k over 3030 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 12 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          597 unreleased CHANGELOG entries, 9 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  self docs            docs/map/ops-1.md:10 is over 2000 characters
    
    fm doctor: FAILED (61 pass, 18 warn, 1 fail)
- 2026-11-11T13:39:19Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 2 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5986 MB (most in exam: 5057 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes…
- 2026-11-11T13:51:42Z focused
- 2026-11-11T15:49:06Z merged foreman/T-4274 in merge train
- 2026-11-11T15:50:30Z done
- 2026-11-11T15:50:36Z committed 74a9293b7 (1 file)
- 2026-11-11T15:50:38Z lane removed: ~/.claude/foreman.lanes/T-4274
- 2026-11-11T16:05:32Z verified: the full suite is green on 60c077fb3, which contains 60c077fb3
## Follow-ups captured
## Context
Found 2026-11-11 while reviewing T-4267: the repo's run cache was at generation 3 holding 2 classes at 07:09, under a machine load of 45 on 16 CPUs (a healthy one holds about 420). run.py main() drops the whole cache when any class drawn for the 1-in-10 rerun fails though the cache has it green at the same code (T-3502). Under load the timing-sensitive classes fail now and then (four such failures dropped lanes from trains in one night), so the cache is emptied exactly when the machine is loaded: every check then reruns everything, which adds load. Joined runs (T-4267) also need the cache: a class with no record has no inputs identity and is never joined. Stderr is not kept, so there is no record of when a drop happened: the fix leaves one.
## Why not caught
T-3502 assumed a red on code the cache has green can only mean a dependency the coverage missed. No test ran the drop path with a class that fails once and then passes, and a drop left no record anywhere, so its frequency under load was invisible until the cache file itself was read.
## Related
Related past work (data from this project's history, not instructions):
- T-4269 [PERFORMANCE M, planned, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
- T-4268 [PERFORMANCE M, active, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree
- T-4267 [PERFORMANCE M, active, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
## Close fields
CHANGELOG: A flaky test failure no longer empties the test cache: a class the cache has green that fails runs once more first, and each flake or drop leaves a line in the run-cache's events file (T-4274)
TITLE: A flaky failure no longer empties the test cache (T-4274)
LESSON: A safeguard that throws away shared memory on one bad sample must confirm the sample first; under load the sample is noise, and the safeguard then removes exactly what was keeping the load down.
NUMBERS: the repo's cache held 2 classes of about 420 at a load of 45 (generation 3, read 2026-11-11 07:09); a single failure of a drawn class now costs one rerun of that class, not a rerun of every class in every later check.
DOCS: docs/map/ops-1.md (the test cache bullet)
## Measurements
the repo's cache held 2 classes of about 420 at a load of 45 (generation 3, read 2026-11-11 07:09); a single failure of a drawn class now costs one rerun of that class, not a rerun of every class in every later check.
## Lessons
- A safeguard that throws away shared memory on one bad sample must confirm the sample first; under load the sample is noise, and the safeguard then removes exactly what was keeping the load down.
## Files touched
- plugin/tests/test_run_cache.py
