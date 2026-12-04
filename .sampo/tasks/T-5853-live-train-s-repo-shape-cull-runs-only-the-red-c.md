---
id: T-5853
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-22T13:59:45Z
updated: 2026-11-22T21:33:35Z
asked: derived
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-22T14:00:29Z
plan0_scope: [plugin/lib/sampo/train.py]
pilot_for: 2026-11-22T14:14:50Z
review_tree: 2e2f2fdfd9a5
builder_returned: 2026-11-22T14:14:50Z
reviewed_tip: 6129596f9f15ab71bcf764f847fc40efb20e0826
accepted_at: 1795356915.0
lane_stop: merged 2026-11-22T15:10:10Z
ptier: normal
ptier_why: claimed M; 275 changed lines
verified: strong
unproven: [docs, perf-typed]
changes_asked: abc27cee32e6f4225
changes_asked_at: 2026-11-22T21:33:35Z
changes_asked_tree: ae44133e94ac
---
# Live train's repo-shape cull runs only the red classes on each subset tree, one full run on the kept build
## Raw request
> Live train's repo-shape cull runs only the red classes on each subset tree, one full run on the kept build
## Interpretation
Reading 1: once the live batch's repo-shape run is red on classes X (train.shape_split), every subset tree the cull (_shape_cull) judges runs only X (python3 plugin/tests/run.py Module.Class ...), not the whole repo-shape module set; the kept build then gets one full repo-shape run before it lands. Tonight a cull judged 11 trees at about 4 min each under load 38 (07:21 train still culling at 08:00); X alone runs in seconds. Reading 2: skip the cull entirely and park every suspect lane the red classes name. Rejected: it parks innocent lanes and the bisect exists to avoid that (T-5806).
## Assumptions (confidence)
## Acceptance criteria
- [x] A red batch's cull runs each subset tree on the red classes only and the kept build once on the full repo-shape set — verify with `python3 plugin/tests/run.py test_lane_train -k shape_cull`
- [x] A class red only on the kept build's full run gets one more split on that class, then the land stops with nothing parked — verify with `python3 plugin/tests/run.py test_lane_train -k shape_confirm`
## Non-goals
## Approach (options → choice → why)
Complete version: subset trees run only the red classes; the cull's budget counts their real seconds; the kept build gets one full shape run (a cache hit when its tree was already judged in full); a new red there runs one more split on those classes, then stops with nothing parked; a narrowed run that names no class or is cut is no verdict, as today.
1) Narrow subset runs to the red classes plus one full confirm on the kept build. Likely outcome: an 11-tree cull drops from about 44 min to about 5 (11 small runs plus one full). Failure mode: a subset turns a different shape class red that the full batch did not; the confirm run catches it before landing.
2) Run the subset trees in parallel at full width. Likely outcome: wall time drops by the parallel factor. Failure mode: under load 38 the test slots are already full, so parallel trees starve builders and verify runs.
3) Cache shape verdicts per lane across trains (judge each lane's tree alone ahead of the train). Likely outcome: most culls start with a known culprit. Failure mode: reds come from pairs of lanes, which per-lane runs never see.
4) do less: narrow the subset runs and skip the confirm run. Likely outcome: fastest. Failure mode: a subset-only red class lands and the behind-verify has to revert it.
Choice 1 (85%): it removes the long pole of every red train with the same safety as today (the kept tree still passes the full shape set before it lands).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md; past FIXes T-3994, T-4007, T-4029, T-4455, T-4889.
## Execution prompt
## Steps
1. [x] Test first: a fake shape runner records each run's class list; a 4-lane batch red on one class asserts subset runs name only that class and the kept build runs the full set once
2. [x] _shape_run takes an optional class list; shape_split's shape() passes first.names for subset trees; after _shape_cull, run the full set on the kept tree unless seen has its full verdict
3. [x] A new red on the confirm run: one more shape_split on those classes (depth 1), else PolicyError with nothing parked; docs line in MASTER.md's train section and CHANGELOG
## Resume here
## Docs impact
docs/map/files-lib-6.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k shape_cull -k shape_confirm` → exit 0 · Ran 7 tests in 2.9s (7 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 2s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 2s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 2s; cpu 5.7 s) / OK [ran] [tree 2e2f2fdfd9a5] [world c30dcdb9a4] (2026-11-22T14:03:56Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 2 tests in 1.0s (2 jobs, 16 at a time; slowest: Train.test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red 0s, Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 0s; cpu 0.9 s) / OK [ran] [tree 2e2f2fdfd9a5] [world c30dcdb9a4] (2026-11-22T14:03:58Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k shape_confirm` → exit 0 · Ran 2 tests in 2.6s (2 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 2s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 2s; cpu 3.5 s) / OK [ran] [tree 2e2f2fdfd9a5] [world c30dcdb9a4] (2026-11-22T14:04:01Z)
- (audit intent) `test_lane_train -k shape_cull -k shape_confirm green; -k shape 17 OK after the fix round; 446 tests across test_lane_train test_accept_shape test_train test_left_out test_docs OK` → pass: a red batch's cull runs subset trees on the red classes only and the kept build once on the whole set, with one more split for a class red only there [tree df594731ea33] (2026-11-22T14:15:13Z)
- (audit adversary) `fm-reviewer traced every landing path for a tree red on the whole set, and the class-name parsing into the command` → pass: every kept build gets a whole run (or is the batch tree already judged whole); names pass a strict fullmatch, one bad name runs the whole set; fix round anchors the no-match phrase and runs a broken-import module bare [tree df594731ea33] (2026-11-22T14:15:13Z)
- (audit edge) `checked a second red on the confirm run and a cut` → pass: PolicyError with nothing parked; parks are written only after the kept build is green [tree df594731ea33] (2026-11-22T14:15:13Z)
- (audit operator) `checked cost` → pass: an 11-tree cull goes from ~11 whole runs (~4 min each under load) to 11 red-class runs plus one whole run; the 07:21 train's cull took 41.6 min [tree df594731ea33] (2026-11-22T14:15:13Z)
- (audit maintainer) `read _shape_selectors, _shape_run, shape_split` → pass: inner split(first, pool), budget meaning kept; files-lib-6 line updated [tree df594731ea33] (2026-11-22T14:15:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k shape_cull` → exit 0 · Ran 6 tests in 3.3s (6 jobs, 16 at a time; slowest: Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 2s, Train.test_live_shape_cull_all_red_a_class_red_in_every_subset_tree_parks_no_lane_and_the_land_says_so 2s, Train.test_shape_cull_tries_the_lanes_the_red_classes_name_first_and_stops_on_a_cut 0s; cpu 4.2 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:53:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k shape_confirm` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 3s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 2s; cpu 4.2 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:53:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6129596f9)` → as recorded before the merge, after lane tip 6129596f9 [tree 41d53b355d33] (2026-11-22T19:53:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6129596f9)` → as recorded before the merge, after lane tip 6129596f9 [tree 41d53b355d33] (2026-11-22T19:53:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6129596f9)` → as recorded before the merge, after lane tip 6129596f9 [tree 41d53b355d33] (2026-11-22T19:53:44Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6129596f9)` → as recorded before the merge, after lane tip 6129596f9 [tree 41d53b355d33] (2026-11-22T19:53:44Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6129596f9)` → as recorded before the merge, after lane tip 6129596f9 [tree 41d53b355d33] (2026-11-22T19:53:44Z)
## Log
- 2026-11-22T13:59:45Z created
- 2026-11-22T14:00:06Z set priority=urgent
- 2026-11-22T14:00:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5853.builder.md
- 2026-11-22T14:00:29Z focused
- 2026-11-22T14:00:29Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-22T14:06:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T14:14:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:10Z merged worktree-agent-abea3bb47f357b1e3 in merge train
- 2026-11-22T19:53:23Z scope: widened by the lane diff reviewed and merged at tip 6129596f9 (land)
- 2026-11-22T19:53:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:53:57Z done
- 2026-11-22T19:53:57Z land: close commit pending
- 2026-11-22T20:30:49Z committed 7c7400bef (1 file)
- 2026-11-22T20:30:50Z land: close committed
- 2026-11-22T20:30:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abea3bb47f357b1e3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5590 [FEATURE S, active, 3 steps] Catch it earlier (T-5506): the live train lands lanes without the repo-shape classes…
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: A live train's repo-shape cull now runs each subset tree on the red classes alone and the kept build once on the whole set, with one more split for a class red only there (T-5853).
TITLE: Live train's repo-shape cull runs only the red classes on subset trees (T-5853)
LESSON: A search that repeats an expensive check should run only what was red on every probe and confirm the whole once at the end.
NUMBERS: 11-tree repo-shape cull: about 11 full runs (about 4 min each under load) → 11 red-class runs (seconds) plus one full run (estimate from the brief; the stand-in test counts 3 whole runs for a 4-lane batch)
DOCS: docs/map/files-lib-6.md
LENSES: cost: one extra whole run per train, two at most, replacing about 11 whole runs per cull × a few red trains a day; error: a cut or a second new red on the kept build raises a PolicyError and parks nothing, so it fails closed; races: `trunk_watch()` runs before each subset run and before the confirm run, so a moved trunk ends the search; test: `test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full` fails without the change; input: class names from test output are matched against a strict module[.Class] pattern before they go into a command, otherwise the whole set runs.
## Measurements
11-tree repo-shape cull: about 11 full runs (about 4 min each under load) → 11 red-class runs (seconds) plus one full run (estimate from the brief; the stand-in test counts 3 whole runs for a 4-lane batch)
## Lessons
- A search that repeats an expensive check should run only what was red on every probe and confirm the whole once at the end.
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
