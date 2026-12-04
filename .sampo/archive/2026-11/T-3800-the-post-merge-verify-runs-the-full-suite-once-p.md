---
id: T-3800
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T00:43:40Z
updated: 2026-11-08T20:47:26Z
base: 40af235237fe0070ccea6df3b5d34b90714b73e3
base_tree: 3e966a992e0561642855c18f8cf79bf1b8177cd8
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T01:03:45Z
plan0_scope: []
lane_stop: merged 2026-11-08T02:51:33Z
lane_verified: b10757f1072ca287a756bf145b75436a55fc5f78
verified: strong
unproven: [meaning, perf-typed]
---
# The post-merge verify runs the full suite once per landed merge, one after another: at…
## Raw request
> PERFORMANCE!: the post-merge verify runs the full suite once per landed merge, one after another: at 18:45 on 2026-11-07 it was on T-3677 (landed 13:51) with T-3714, T-3692, T-3678, T-3690 and T-3696 pending behind it, each run 30-80 min under load; that is six full suites where one would do. Verify the newest landed merge: green there verifies every merge below it whose code is still in the tree; only a red tip bisects, on its red classes (as T-3602 does for trains). Keep the 1-in-6 uncached run. Target: verify lag under one train's length and one full suite per train, not per merge
## Interpretation
Reading A (chosen): T-3446 already runs one suite on main's HEAD first when several merges wait, and green there covers them all; but any red in that run (one flaky class under load, which the runner log shows happening on most verifies today) drops it back to a full suite per merge, oldest first: six suites where one would do. Make the HEAD run hold up like a merge's own verify: its red classes rerun alone at HEAD (green: flaky, the HEAD pass stands and covers all); red alone: those classes alone bisect the pending merges to the first one red, everything before it is covered green, and only that merge gets the full per-merge verify (its revert, inherited and unrelated rules unchanged). Reading B (ruled out): build tip-first anew; it exists (pm_run, _pm_cover).
## Assumptions (confidence)
## Acceptance criteria
- [x] A HEAD run red only in a class that passes alone covers every pending merge (noted flaky) with no per-merge full suite — verify with `python3 plugin/tests/run.py test_lanes -k PostMergeVerify`
- [x] A HEAD red that stays red alone is narrowed by those classes alone to the first pending merge red, merges before it are covered green, and only that one gets the full per-merge verify — verify with `python3 plugin/tests/run.py test_lanes -k PostMergeVerify`
## Non-goals
- The 1-in-6 uncached run and its recorded pass (T-3638, T-3666): unchanged; _pm_green_at keeps them.
- The revert, inherited, unrelated and flaky rules of pm_verify for the one merge a red is narrowed to: unchanged.
## Approach (options → choice → why)
1. Use what exists: in pm_run, when _pm_green_at(HEAD) is red, take its red classes (pm_classes) and rerun them alone at HEAD with pm_rerun_cmd (as pm_verify does, T-3216); green alone covers every pending merge (flaky noted); red alone bisects the pending merges with that narrowed command and covers those before the first red. Likely: one suite plus a few class reruns per batch. Fails if: a red that only shows in the full suite and not alone hides a real break; the per-merge verify has the same rule today. 2. Do less: only the flake rerun at HEAD. Fails if: a real red still costs a full suite per older merge. 3. Parallel per-merge verifies. Fails if: same CPU, more load. Choice 1 (80%): reuses pm_rerun_cmd, pm_classes and _pm_cover as they are.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tip-first claim, covered-green, narrowed walk back on red; tests
## Resume here
## Docs impact
none: post-merge verify internals (lanes.py)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → ✗ exit 1 · Ran 37 tests in 65.2s (1 jobs, 16 at a time; slowest: PostMergeVerify 14s) / FAILED (1 classes: test_lanes.PostMergeVerify) [ran] [tree f5dd7f2c6704] [world 3c28630d6b] (2026-11-08T01:09:00Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lanes test_close_gates test_lane_train test_lane_land` → exit 0 · Ran 31 tests in 637.5s (23 jobs, 16 at a time; slowest: ProbeDown 4s, CloseGates.test_a_file_its_scope_log_names_is_committed_with_it 3s, CloseGates.test_a_sentinel_run_on_a_tree_edited_since_the_clos [ran] [tree 2e13e47b231e] [world 3c28630d6b] (2026-11-08T01:21:00Z)
- (audit intent) `today's case (one HEAD run red in a flaky class, then six full suites oldest first) now costs one suite and a class rerun; a real red costs log2(N) class reruns plus one full verify of the culprit` → no issues [tree 0d24a5cea87a] (2026-11-08T01:21:01Z)
- (audit edge) `requeued merges (after_reverts) keep the oldest-first walk, since their trees are rebuilt with reverts; a timeout names no classes and falls back as before; a red only after the newest pending merge (HEAD has later commits) returns None and falls back; existing T-3446/T-3456 tests unchanged and green` → no issues [tree 0d24a5cea87a] (2026-11-08T01:21:01Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → exit 0 · Ran 37 tests in 19.7s (37 jobs, 16 at a time; slowest: PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 2s, PostMergeVerify.test_the_head_probe_records_a_full_pass 2s, PostMergeVe [ran] [tree 2e13e47b231e] [world 3c28630d6b] (2026-11-08T02:15:05Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → exit 0 · Ran 37 tests in 19.3s (37 jobs, 16 at a time; slowest: PostMergeVerify.test_a_flaky_red_on_the_newest_still_settles_every_older_pending_one 3s, PostMergeVerify.test_a_crash_is_never_excused_even_for_a [ran] [tree 2e13e47b231e] [world 3c28630d6b] (2026-11-08T02:15:26Z)
- (audit edge) `Read git diff M^1 M (lanes.py pm_run/_pm_first_red/_pm_green_at); ran test_lanes (OK)` → clean: red narrowing reruns only named classes, flaky green only when HEAD passes them alone, requeued merges (after_reverts) keep the old walk; worktrees removed in finally; timeout (124) names nothing. bisect assumes monotone red, noted in its docstring [tree 2e10ced241f2] (2026-11-08T15:38:01Z)
- (audit self) `Read merge b10757f1 diff: lanes.py pm_run red-HEAD narrowing, _pm_cmd_green_at, _pm_first_red bisection, _pm_cover how param, 2 new PostMergeVerify tests; sha passed to git worktree add comes from recorded merges` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:36Z)
- (audit adversary) `Tried injecting through the new exec path: class names parsed from test output reach run_command via pm_rerun_cmd, which refuses anything not matching [\w.]+ (so shell metacharacters or a crafted class line return empty cmd and fall back to the old walk); shas are repo-recorded, not user text; worktrees removed in finally; timeout 124 names no classes` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:37Z)
- (audit edge) `Checked: no reds -> old path; requeued after_reverts merges keep oldest-first walk; newest green alone returns None -> fallback; oldest red returns 0 -> its own verify decides; bisect assumes monotone red (documented); single-element todo` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → exit 0 · Ran 37 tests in 3.5s (1 jobs, 16 at a time; slowest: PostMergeVerify 3s; cpu 2.9 s) / OK [ran] [tree 14d80ff8b25f] [world 3c28630d6b] (2026-11-08T20:47:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → exit 0 · Ran 37 tests in 3.5s (1 jobs, 16 at a time; slowest: PostMergeVerify 3s; cpu 2.9 s) / OK [ran] [tree 14d80ff8b25f] [world 3c28630d6b] (2026-11-08T20:47:14Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 14d80ff8b25f] [world 3c28630d6b] (2026-11-08T20:47:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a887e042e)` → as recorded before the merge, after lane tip a887e042e [tree 14d80ff8b25f] (2026-11-08T20:47:14Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a887e042e)` → as recorded before the merge, after lane tip a887e042e [tree 14d80ff8b25f] (2026-11-08T20:47:14Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a887e042e)` → as recorded before the merge, after lane tip a887e042e [tree 14d80ff8b25f] (2026-11-08T20:47:14Z)
## Log
- 2026-11-08T00:43:40Z created
- 2026-11-08T01:02:53Z planned: it has criteria and steps
- 2026-11-08T01:03:00Z lane: ~/.claude/foreman.lanes/T-3800 on foreman/T-3800
- 2026-11-08T01:03:43Z criterion 1 text: With three pending merges and a green suite, one full suite runs and all three are green, the older two 'covered by' the newest → A HEAD run red only in a class that passes alone covers every pending merge (noted flaky) with no per-merge full suite
- 2026-11-08T01:03:43Z criterion 2 text: A red tip reruns only its red classes on the older merges and marks the first that fails red; the ones before it green → A HEAD red that stays red alone is narrowed by those classes alone to the first pending merge red, merges before it are covered green, and only that one gets the full per-merge verify
- 2026-11-08T01:03:45Z focused
- 2026-11-08T01:03:45Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T02:14:44Z criterion 1 verify: `python3 plugin/tests/run.py test_lanes -k Postmerge` → `python3 plugin/tests/run.py test_lanes -k PostMergeVerify`
- 2026-11-08T02:14:44Z criterion 2 verify: `python3 plugin/tests/run.py test_lanes -k Postmerge` → `python3 plugin/tests/run.py test_lanes -k PostMergeVerify`
- 2026-11-08T02:51:33Z merged foreman/T-3800 in merge train
- 2026-11-08T02:52:54Z verified: the full suite is green on cf502ccf8, which contains b10757f10
- 2026-11-08T17:59:02Z close-prep: self, adversary, edge audits recorded
- 2026-11-08T20:47:17Z done
- 2026-11-08T20:47:26Z lane removed: ~/.claude/foreman.lanes/T-3800
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3446 [FIX M, done, 1 steps] The post-merge suite reverts a merge whose red classes are red at its parent too… — lesson: A verifier that runs one job per event falls be…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3666 [PERFORMANCE M, active, 4 steps] Sampo ship pushes the newest commit the post-merge verify passed, reusing its green full…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: The post-merge verify no longer falls back to one full suite per landed merge when its one run on main's HEAD goes red: the red classes rerun alone at HEAD (green: a flake, and the HEAD run covers every pending merge), or else alone on the pending merges to the first one they fail on; the merges before it are covered, and only that merge gets its own full verify (T-3800)
TITLE: Post-merge verify narrows a red HEAD run instead of a suite per merge (T-3800)
LESSON: A shortcut that is all-or-nothing on a noisy signal (one flaky class) gives up its saving exactly when the machine is busiest; give it the same flake and narrowing rules as the slow path it replaces.
NUMBERS: none: not measured after landing; the brief's own count is six full suites (30-80 min each under load) where one HEAD run plus the red classes alone now serve
DOCS: none: post-merge verify internals (lanes.py)
## Measurements
none: not measured after landing; the brief's own count is six full suites (30-80 min each under load) where one HEAD run plus the red classes alone now serve
## Lessons
- A shortcut that is all-or-nothing on a noisy signal (one flaky class) gives up its saving exactly when the machine is busiest; give it the same flake and narrowing rules as the slow path it replaces.
## Plan gaps
- failed first: step 1 tip-first claim, covered-green, narrowed walk back on red; tests
## Files touched
- plugin/bin/sampo
- plugin/lib/sampo/models.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- plugin/tests/test_models.py
- plugin/tests/test_ui_cache.py
