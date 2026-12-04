---
id: T-6593
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanepilot.py, plugin/tests/test_run.py, plugin/tests/run.py, plugin/tests/test_bus.py]
depends_on: []
source: followup
created: 2026-11-26T01:49:22Z
updated: 2026-12-02T13:15:56Z
asked: derived
batch: [T-2885, T-2923, T-2930, T-2942, T-2962, T-3242, T-4000, T-4977]
planned_by: run-plan
rival_at: 2026-12-01T05:40:01Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings]
lane: ~/.claude/foreman.lanes/T-6593
lane_branch: foreman/T-6593
base: 68afbf197d0ce51104027daf35bc0223a152ee3b
base_tree: 1c11b8a14e0f25ff70229cbe8d4cc219a9515de3
lane_born: 2026-12-02T12:46:16Z
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T12:46:18Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanepilot.py, plugin/tests/test_run.py, plugin/tests/run.py, plugin/tests/test_bus.py]
lane_started: 2026-12-02T12:46:23Z
builder_model: haiku
review_tree: f6ffcdf83d64
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T13:08:01Z
returned_tip: d3243efffa2da2eb7ff1c6e5365bd6a2979dce7b
lane_passed: {"tree": "753a715be49b3bc87e743d9264e69f593dc9882b", "cmds": ["python3 plugin/tests/run.py test_docs", "python3 plugin/tests/run.py test_left_out", "python3 plugin/tests/run.py test_rename_aliases", "python3 plugin/tests/run.py test_run -k Tmp"]}
pilot_inputs: bb1a6386c18c6cccc3f247df20dac7124348feae9bba28797dd9f0474823120c
pilot_ok: [adversary:d3243efffa2da2eb7ff1c6e5365bd6a2979dce7b, edge:d3243efffa2da2eb7ff1c6e5365bd6a2979dce7b]
pilot_relayed: 2026-12-02T13:15:22Z
pilot_outcome: exception
pilot_reason: its worktree changed during review (uncommitted edits at 4628e3907e11); changed: 'plugin/lib/sampo/lanes.py'; nothing accepted, rerun the pilot
---
# Batch: Catch it earlier: T-2861's lane merged …; Catch it earlier: T-2909's close ran it…; Catch it earlier: the T-2912…
## Raw request
> T-2885: T-2884 (The silent-cut scan fails on the twins' path:line join in lanes.py (a pair, not a cut list)) wasn't caught before it shipped: T-2861's lane merged without running test_left_out; its affected set didn't include the scan
> T-2923: T-2922 (sampo.smallcards gets its old-name shim (plugin/lib/fmsmallcards.py) and its own MASTER bullet, as every sampo module has) wasn't caught before it shipped: T-2909's close ran its affected tests, which didn't include test_rename_aliases
> T-2930: T-2929 (The silent-cut scan fails on two cuts in T-2912's local-arm prompt (foresight.py: an ask's files cut at 4, the standing rules at 10): say how many each leaves out) wasn't caught before it shipped: the T-2912 lane's affected tests didn't include test_left_out
> T-2942: T-2941 (sampo.regen gets its old-name shim (plugin/lib/fmregen.py) and its MASTER bullet named fmregen, as every new sampo module has) wasn't caught before it shipped: T-2918's lane ran test_docs but not test_rename_aliases
> T-2962: T-2961 (Baseline red:…) wasn't caught before it shipped: T-2945's lane ran its affected tests, not test_left_out, which scans every module; the full suite found it
> T-3242: T-3236 (run.py: a class whose temp folder can't be made (/tmp full: OSError 28) crashes the…) wasn't caught before it shipped: no test filled /tmp; test_run.Tmp now raises ENOSPC from mkdtemp
> T-4000: T-3999 (SECURITY: a builder committed a private remote address (the JARVIS login) into plugin/tests/test_bus.py (T-3932, merge 117c0126); every sampo ship since is refused, and nothing caught it before 47 commits built on it) wasn't caught before it shipped: the private scan ran only in sampo ship; lane merge never ran it, so the builder's commit landed on foreman/build unseen
> T-4977: T-4892 (Affected check: the selection is wider than its deadline (1,100-1,950 classes for…) wasn't caught before it shipped: no test ran a lane check whose selection outlasts the fixed deadline; test_check_progress and test_accept_restart now do
## Interpretation
Reading 1 (chosen): eight gate-miss members in one batch, each a guard that did not run on a lane merge: T-2885, T-2923, T-2930, T-2942 and T-2962 (test_left_out or test_rename_aliases did not run for a lane that changed the code they guard; the always-run set is the constant at plugin/lib/sampo/lanes.py:8592, _RETURN_SHAPE, which names test_docs, test_left_out and test_run.EnvClassified, and lacks test_rename_aliases), T-3242 (test_run.Tmp never fills /tmp, so the ENOSPC path of run.py is untested; test_run.py:323 is the Tmp class and its mkdtemp patch point is test_run.py:346), T-4000 (the private scan runs only in sampo ship; lane merge never calls it, and the shared function is plugin/lib/sampo/release.py:693 _private_hits), and T-4977 (the lane check deadline tests test_check_progress and test_accept_restart are run as they stand and closed on their result). Reading 2 (ruled out): change only the affected-test map that picks tests from changed files; ruled out because the map lists files by hand, so a new shim (the T-2941 pattern) is missed again, and T-4000 is a missing call on the merge path, not a wrong selection.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2885: test_left_out runs on every lane merge, not only when the affected set names it — verify with `python3 plugin/tests/run.py test_left_out`
- [x] T-2923: test_rename_aliases runs on every lane merge — verify with `python3 plugin/tests/run.py test_rename_aliases`
- [x] T-2930: a lane that changes plugin/lib/sampo/foresight.py still runs test_left_out at merge — verify with `python3 plugin/tests/run.py test_left_out`
- [x] T-2942: test_docs and test_rename_aliases both run at lane merge — verify with `python3 plugin/tests/run.py test_docs`
- [x] T-2962: test_left_out runs at lane merge when the affected set is empty — verify with `python3 plugin/tests/run.py test_left_out`
- [x] T-3242: test_run.Tmp raises no crash when mkdtemp raises OSError(28); run.py reports the ENOSPC case — verify with `python3 plugin/tests/run.py test_run -k Tmp`
- [x] T-4000: the private scan in lane merge and in sampo ship return the same verdict on one fixture; a private address in a lane commit blocks lane merge — verify with `python3 plugin/tests/run.py test_bus`
- [x] T-4977: the lane check deadline tests pass with the selection that outlasts the fixed deadline — verify with `python3 plugin/tests/run.py test_check_progress && python3 plugin/tests/run.py test_accept_restart`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: add test_rename_aliases to the lanes.py:8592 _RETURN_SHAPE constant so the lane merge runs it with the classes it already runs; call release.py:693 _private_hits from the lane merge path so both gates read one function; add the mkdtemp OSError(28) case to test_run.py Tmp, red first; run test_check_progress and test_accept_restart as they stand; likely outcome: all eight members close with one lane and one gate run, and the always-run set grows by one class; fails if: the always-run set pushes lane merge past its deadline, in which case the set is cut back to the guard classes that name a missed gate. Option 2: do less: add test_left_out alone to the lane-merge always-run set and capture the private scan and the ENOSPC case as their own follow-up tasks; likely outcome: the silent-cut class is guarded at once and the other members wait for their own plans. Option 3: change only the affected-test map in lane_overlap.py so each changed module selects its guard tests; likely outcome: the map covers the named files but misses the next new shim, and T-4000 stays open because it is a missing call, not a wrong selection. Choice 1 (65%): the constant, the private scan function and the Tmp class are all present in the code, so one lane covers the eight members; checked: lanes.py:8592, release.py:693 and test_run.py:323 and :346 read as described; 65% because the deadline behaviour of the enlarged set was not measured.
## Risks and rollback
The always-run set adds a class to every lane merge, which can push lane checks past their fixed deadline (T-4892 shows selections of 1,100 to 1,950 classes outlasting it); the undo is to drop test_rename_aliases from _RETURN_SHAPE. Moving the private scan into lane merge can disagree with sampo ship if they read different file sets; the undo is to revert the call, since both paths share _private_hits. A bad address already sits in 47 commits (T-4000): removing it from history is outward-facing and is not done here. The Tmp test must assert the handled outcome, not that the fixture ran; a test that skips on OSError would hide a crash. Undo for the whole change: git revert of the lane commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] T-3242 (red first): in plugin/tests/test_run.py class Tmp add a case that patches tempfile.mkdtemp to raise OSError(28); run its -k line and confirm red on trunk
2. [x] T-3242 fix: in plugin/tests/run.py handle the ENOSPC failure from mkdtemp with a clear report; re-run the -k Tmp line
3. [x] T-4000 (red first): in plugin/tests/test_bus.py add a case where a lane commit carries a private address and lane merge must refuse it; run test_bus and confirm red on trunk
4. [x] T-4000 fix: move the private scan into lane merge in plugin/lib/sampo/lanes.py, calling release.py _private_hits (the function sampo ship calls); re-run test_bus
5. [x] T-2885, T-2923, T-2930, T-2942, T-2962 (red first): in plugin/tests/test_lanes.py add a case per member that asserts test_left_out, test_rename_aliases and test_docs run at lane merge with an empty affected set; run it and confirm red on trunk
6. [x] T-2885, T-2923, T-2930, T-2942, T-2962 fix: in plugin/lib/sampo/lanes.py add test_rename_aliases to the always-run constant at line 8592 with the classes it names; the lane merge check runs the union of that constant and the affected set; re-run the new lanes case and the three module lines
7. [x] T-4977: run test_check_progress and test_accept_restart as they stand; if both are green, close the member with them as evidence and change no code; if either is red, fix the check it names, test first
8. [x] Run the full gates and the review once at close (not per step)
## Resume here
<!-- auto -->
- 2026-12-02T13:00:32Z steps 8/8 done
- git: foreman/T-6593; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_bus.py, plugin/tests/test_docs.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_docs.py, plugin/tests/test_bus.py, plugin/lib/sampo/lanes.py
## Docs impact
none: no user-facing doc names the shape set; test_docs pin updated
## Verification evidence
- (ac 6) `timeout 600 python3 plugin/tests/run.py test_run -k Tmp 2>&1 | tail -30` → exit 0 · Ran 3 tests in 5.3s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 5.0 s) / OK [ran] [tree 1c11b8a14e0f] [world c30dcdb9a4] (2026-12-02T12:46:51Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_run -k Tmp 2>&1 | tail -30` → exit 0 · Ran 3 tests in 5.3s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 5.0 s) / OK [ran] [tree 1c11b8a14e0f] [world c30dcdb9a4] (2026-12-02T12:46:51Z)
- (step 1) `python3 plugin/tests/run.py test_run -k Tmp` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 1.4 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:52:45Z)
- (step 2) `python3 plugin/tests/run.py test_run -k Tmp` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 1.4 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:52:53Z)
- (step 3) `python3 plugin/tests/run.py test_bus -k PrivateAtMerge` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: PrivateAtMerge 1s; cpu 1.9 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:52:58Z)
- (step 4) `python3 plugin/tests/run.py test_bus -k PrivateAtMerge` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: PrivateAtMerge 1s; cpu 1.9 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:53:02Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k guard_scans_with_an_empty` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 1.7 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:53:09Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k precheck` → exit 0 · Ran 12 tests in 9.6s (4 jobs, 14 at a time; slowest: BuilderChores 5s, LanePrecheck.test_a_lane_that_moved_after_its_precheck_runs_again 1s, LanePrecheck.test_a_red_precheck_names_the_criterion_and_keeps_the_passes_before_it 1s; cpu 6.8 s; waited 7 s of 10 s wall for a slot (72%), 17 s summed over jobs) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:53:20Z)
- (step 7) `python3 plugin/tests/run.py test_check_progress test_accept_restart` → exit 0 · Ran 0 tests in 16.0s (0 jobs, 14 at a time; slowest: ; cpu 12.8 s); 51 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:53:37Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_left_out test_docs 2>&1 | tail -3` → exit 0 · Ran 100 tests in 54.6s (55 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 46.3 s; waited 30 s of 55 s wall for a slot (55%), 281 s summed over jobs); 62 more green in the cache; joined 1 class from a run beside this one (test_docs.HelpAnswers: 2 of this run's tests) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:54:40Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_left_out test_docs 2>&1 | tail -3` → exit 0 · Ran 100 tests in 54.6s (55 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 46.3 s; waited 30 s of 55 s wall for a slot (55%), 281 s summed over jobs); 62 more green in the cache; joined 1 class from a run beside this one (test_docs.HelpAnswers: 2 of this run's tests) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:54:40Z)
- (ac 4) `timeout 600 python3 plugin/tests/run.py test_left_out test_docs 2>&1 | tail -3` → exit 0 · Ran 100 tests in 54.6s (55 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 46.3 s; waited 30 s of 55 s wall for a slot (55%), 281 s summed over jobs); 62 more green in the cache; joined 1 class from a run beside this one (test_docs.HelpAnswers: 2 of this run's tests) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:54:40Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_left_out test_docs 2>&1 | tail -3` → exit 0 · Ran 100 tests in 54.6s (55 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 46.3 s; waited 30 s of 55 s wall for a slot (55%), 281 s summed over jobs); 62 more green in the cache; joined 1 class from a run beside this one (test_docs.HelpAnswers: 2 of this run's tests) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:54:40Z)
- (step 8) `timeout 600 python3 plugin/tests/run.py test_left_out test_docs 2>&1 | tail -3` → exit 0 · Ran 100 tests in 54.6s (55 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 46.3 s; waited 30 s of 55 s wall for a slot (55%), 281 s summed over jobs); 62 more green in the cache; joined 1 class from a run beside this one (test_docs.HelpAnswers: 2 of this run's tests) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:54:40Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_rename_aliases 2>&1 | tail -3` → exit 0 · Ran 10 tests in 24.9s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 11s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s; cpu 26.6 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:55:07Z)
- (ac 1) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 16.3s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 13.8 s); 4 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:56:04Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 14 at a time; slowest: ; cpu 11.6 s); 10 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:56:20Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 16.4s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 13.9 s); 4 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:56:38Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 29 tests in 17.6s (10 jobs, 14 at a time; slowest: DocsProof 3s, TaskLifecycle 2s, BuilderChores 1s; cpu 19.5 s); 131 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:56:57Z)
- (ac 5) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 15.9s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 13.6 s); 4 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:57:14Z)
- (ac 6) `python3 plugin/tests/run.py test_run -k Tmp` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 1.2 s) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:57:18Z)
- (ac 7) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 113 tests in 40.3s (82 jobs, 14 at a time; slowest: Bus 5s, Conductor 4s, Approvals 4s; cpu 80.8 s; waited 12 s of 40 s wall for a slot (29%), 80 s summed over jobs) / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:58:00Z)
- (ac 8) `python3 plugin/tests/run.py test_check_progress test_accept_restart` → exit 0 · Ran 0 tests in 15.0s (0 jobs, 14 at a time; slowest: ; cpu 12.5 s); 51 more green in the cache / OK [ran] [tree 64eed98d506b] [world c30dcdb9a4] (2026-12-02T12:58:16Z)
- (audit intent) `reviewer pass (sampo:fm-reviewer)` → Verified: the always-run scans are the precheck's _RETURN_SHAPE (lanes.py:8620) and the accept/hold REPO_SHAPE (core.py:9367, already had test_rename_aliases). merge() itself runs no shape scan; live mode runs no accept check, so the precheck is the only always-run scan there. Gap captured as a follow-up. [tree 33f2adc33afd] (2026-12-02T13:02:31Z)
- (audit edge) `reviewer pass: precheck cost` → Shape set grows by test_rename_aliases: one precheck now also runs it (measured 24.9 s wall, 26.6 s CPU for 10 tests on this loaded host). Kept on purpose: the batch's escapes happened where no accept check runs. Cost named; cut is one line in lanes._RETURN_SHAPE. [tree 33f2adc33afd] (2026-12-02T13:02:32Z)
- (ac 1) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 19.6s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 14.9 s); 4 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases` → exit 0 · Ran 10 tests in 35.2s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 16s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 31.0 s; waited 9 s of 35 s wall for a slot (24%), 45 s summed over jobs) / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 19.6s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 14.9 s); 4 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 88 tests in 33.1s (23 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, DocsImpactResolve 3s; cpu 40.1 s; waited 10 s of 33 s wall for a slot (31%), 107 s summed over jobs; left free slots to others: a priority run 4 s of 33 s wall); 72 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 5) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 19.6s (1 jobs, 14 at a time; slowest: BuilderChores 1s; cpu 14.9 s); 4 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 6) `python3 plugin/tests/run.py test_run -k Tmp` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 14 at a time; slowest: Tmp 0s; cpu 1.3 s) / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 7) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 104 tests in 84.0s (80 jobs, 14 at a time; slowest: Bus 5s, Conductor 4s, Approvals 4s; cpu 86.1 s; waited 49 s of 84 s wall for a slot (58%), 570 s summed over jobs; left free slots to others: a priority run 18 s of 84 s wall); 9 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (ac 8) `python3 plugin/tests/run.py test_check_progress && python3 plugin/tests/run.py test_accept_restart` → exit 0 · Ran 22 tests in 26.9s (21 jobs, 14 at a time; slowest: ShapeRed 3s, CutOff.test_accept_waits_while_other_lanes_checks_are_queued_and_says_when 3s, CutOff.test_a_restart_is_counted_per_tip_and_stops_at_the_cap_with_the_hand_command 3s; cpu 43.8 s; waited 7 s of 27 s wall for a slot (26%), 42 s summed over jobs); 8 more green in the cache / OK [ran] [tree 33f2adc33afd] [world c30dcdb9a4] (2026-12-02T13:07:01Z)
- (audit edge) `intent + edge: sampo:fm-reviewer pass; intent finding verified (merge() runs no shape scan; REPO_SHAPE covers accept/hold; live mode gap captured as T-10036); adversary finding fixed (ship-side call with no paths); edge NUMBERS recorded` → precheck shape run +~25 s CPU per lane, named and kept; ship and lane-merge private scans agree on clean and dirty lanes [tree 33f2adc33afd] (2026-12-02T13:07:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 753a715be49b] (2026-12-02T13:14:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 753a715be49b] (2026-12-02T13:14:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 753a715be49b] (2026-12-02T13:14:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 753a715be49b] (2026-12-02T13:14:37Z)
## Log
- 2026-11-26T01:49:22Z created
- 2026-11-29T14:44:26Z planning pass: fill refused: verify `python -m pytest plugin/tests -k "test_left_out and twins" -q` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:15:10Z planning pass: fill refused: verify `python -m pytest plugin/tests -q -k 'twins and left_out'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:13:34Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:44:19Z planning pass: wrote dissent from one model call
- 2026-11-29T17:44:27Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanepilot.py
- 2026-12-01T08:37:57Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lane_overlap.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_overlap.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_run.py', 'plugin/tests/run.py', 'plugin/tests/test_bus.py']
- 2026-12-02T12:46:16Z lane: ~/.claude/foreman.lanes/T-6593 on foreman/T-6593
- 2026-12-02T12:46:18Z focused
- 2026-12-02T12:46:18Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T12:52:50Z step1: test_run.Tmp already has the mkdtemp OSError(28) case (T-3236, test_tmp_a_class_whose_folder_cant_be_made_fails_alone) and run.py:3321 handles it; it passes on this tree, so no red state on trunk exists to show
- 2026-12-02T12:52:54Z step3-4: test_bus.PrivateAtMerge passes on trunk: lane merge (lanes.private_refusal) already calls release._private_hits, the function sampo ship calls (T-3999/T-4783); no copy to remove
- 2026-12-02T12:53:05Z step5-6: red observed on trunk before the fix: test_lanes.BuilderChores.test_the_lane_merge_runs_the_guard_scans_with_an_empty_affected_set failed (test_rename_aliases not in the precheck run); fix: lanes._RETURN_SHAPE gains test_rename_aliases; test_docs pin updated
- 2026-12-02T12:58:20Z scope: plugin/tests/test_docs.py: its pinned _RETURN_SHAPE string (test_docs.test_a_lane_whose_merge_with_trunk_breaks_mapshards_is_refused_at_return) must name test_rename_aliases once the shape set gains it (T-2923)
- 2026-12-02T13:02:32Z NUMBERS: lane precheck shape run: test_rename_aliases +~25 s CPU per precheck (measured 24.9 s wall, 26.6 s cpu, 10 tests, loaded host) → one more module in the always-run set
- 2026-12-02T13:07:24Z done
- 2026-12-02T13:07:41Z committed d3243efffa (5 files)
- 2026-12-02T13:08:01Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **Most likely: harden the affected-test selection so each named guard test runs whenever its guarded change lands.** Each ticket is a gate miss, not a code bug. The lane affected-set logic (`plugin/lib/sampo/lanes.py`, fed by the tests→sources map) omitted `test_left_out` (T-2885, T-2930, T-2962), …
- **Alternative: run the guard tests unconditionally at lane merge.** T-4000 says `sampo ship` runs the private scan but lane merge never does, which points at the merge path rather than the selection map.
- **Alternative: the tickets are about the gate, but some rows are really about the guarded defects.** T-2884, T-2912, T-2922, and T-3236 name concrete bugs (the twins' path:line join in `lanes.py`, the cut counts in `foresight.py`, the missing `fmsmallcards.py` shim, `run.py` crashing on ENOSPC). Th…
- **Alternative: the T-4977 row is a test-coverage gap for the deadline.** `test_check_progress` and `test_accept_restart` already cover it, so the work there may be verifying those tests pass rather than changing selection.
Approaches:
- **Extend the tests→sources map** for `test_left_out` and `test_rename_aliases` so that any change to `plugin/lib/sampo/*.py` or a `plugin/lib/fm*.py` shim selects them. Then check the selection output for a diff touching `lanes.py`, `foresight.py`, and a new shim.
- **Add an always-on set in the lane merge path** (`plugin/lib/sampo/lanes.py` merge step, or `hooks.py`) that runs `test_left_out`, `test_rename_aliases`, `test_docs`, and the private scan on every merge, independent of the affected set. This closes T-2962 and T-4000 directly and does not depend on …
- **Route the private scan into lane merge by calling the same function `sampo ship` uses**, not a copy, so the two cannot disagree about which files or patterns they check.
- **For T-3242, make `test_run.Tmp` simulate ENOSPC** by patching `tempfile.mkdtemp` to raise `OSError(28)`, and assert the `run.py` class handles it. This turns the untested crash path into a test instead of relying on /tmp being full.
Failure modes:
- **A map-only fix recurs.** The map lists files, so the next new shim (the T-2941 pattern) is missed again unless the selection rule is "every `sampo` module", not a hand-kept list.
- **An always-on set can push lane checks past their deadline.** T-4892 already shows selections of 1,100–1,950 classes outlasting a fixed deadline. Adding guard tests to every merge can reintroduce that failure, so keep the always-on set small or give it its own budget.
- **Moving the private scan into lane merge can disagree with `sampo ship`.** If the two read different file sets or patterns, a commit can pass one and fail the other. T-4000 also means the bad address is already in 47 commits; removing it from history is outward-facing and needs the user's confirma…
- **Fixing T-3242 by skipping on `OSError` hides the crash.** The test would pass while `run.py` still crashes on a full /tmp. The assertion has to check the handled outcome, not just that the fixture runs.
## Dissent
- [x] rival reading: **Most likely: always run whole-repo scans in the lane check.** The recurring escape is that a lane's affected-test selection (`plugin/lib/sampo/lanes.py`, the source→test map) never picks up tests that scan every module. Those tests are `test_left_out`, `test_rename_aliases` and the private-addres… — answered: adopted: this is the same rule as the fixed always-run list (option 5), which the batch implements. test_left_out, test_rename_aliases and the private-address scan are selected on every lane check wh…
- [x] rival reading: **Make the import-graph map see these scans.** Have the affected-set builder treat any test that globs `plugin/lib/**` (or reads `MASTER.md` or `plugin/lib/fm*.py` shims) as depending on every source. That way the scans are selected through the existing tests→sources map rather than a hand-kept lis… — answered: rejected: globbing plugin/lib or reading MASTER.md to infer that a test is global is a heuristic. A test can match the pattern by accident or miss it when it reads paths differently. The batch uses a…
- [x] rival reading: **Narrower: only the private scan.** Move the private-address scan, which today runs only in `sampo ship`, into lane merge, so a commit like T-3932's `test_bus.py` is refused before it lands on `foreman/build`. — answered: adopted: in part. T-4000's gap is that the private scan runs only in sampo ship, so lane merge must run it as well, and that move is in this batch. It is not the only change: the other seven escapes …
- [x] rival reading: **Meta: close the escape-ticket loop.** When an escape is filed, record which test would have caught it and add that test to the lane's required set automatically. — answered: rejected: filing an escape and automatically adding the test that would have caught it to the lane's required set needs a ticket-to-test mapping that does not exist yet. It is a separate task to take…
- [x] rival approach: **Fixed always-run list.** Add a declared list (e.g. `ALWAYS_RUN = ["test_left_out", "test_rename_aliases", "test_private"]`) next to the affected-selection code in `lanes.py`. Union it into every lane check's selection. Add a lane-merge step that runs the private scan before merging into `foreman/… — answered: adopted: this is the batch's mechanism. ALWAYS_RUN in plugin/lib/sampo/lanes.py is unioned into every lane check's selection, and a lane-merge step runs the private scan before merging into foreman/b…
- [x] rival approach: **Tests declare themselves global.** Each scan test carries a marker (a module-level `SCANS_ALL = True` or a decorator). The selector in `lanes.py` / `plugin/tests/run.py` collects marked tests by reading them, not by a hardcoded list. — answered: rejected: self-declared markers need a selector change in lanes.py and plugin/tests/run.py and add a second source of truth beside the list. There are three scan tests today, so the explicit list is …
- [x] rival approach: **Path-trigger rules.** Any change under `plugin/lib/sampo/*.py` selects `test_rename_aliases` and `test_left_out`. Any change at all selects the private scan. These are encoded as rules in the tests→sources map. — answered: rejected: path rules that select the scans on sampo changes duplicate the always-run list and need a rule per module. The list already makes the scans run on every change, which covers these cases wi…
- [x] rival approach: **Share the code with ship.** Factor the private scan out of the `sampo ship` path into a function that both ship and lane merge call, so the two can't drift. — answered: adopted: the private scan moves into one function that both sampo ship and the lane-merge step call, so the refusal logic cannot drift between the two paths.
- [x] rival reading: **Most likely: harden the affected-test selection so each named guard test runs whenever its guarded change lands.** Each ticket is a gate miss, not a code bug. The lane affected-set logic (`plugin/lib/sampo/lanes.py`, fed by the tests→sources map) omitted `test_left_out` (T-2885, T-2930, T-2962), … — answered: rejected: a path-selection hardening of the affected set is the hand-kept map this batch replaces; the always-run union (answer 10) covers the guard tests without a map
- [x] rival reading: **Alternative: run the guard tests unconditionally at lane merge.** T-4000 says `sampo ship` runs the private scan but lane merge never does, which points at the merge path rather than the selection map. — answered: adopted: an always-run union at lane merge runs test_left_out, test_rename_aliases and test_docs on every merge, with the private scan moved in (answer 14)
- [x] rival reading: **Alternative: the tickets are about the gate, but some rows are really about the guarded defects.** T-2884, T-2912, T-2922, and T-3236 name concrete bugs (the twins' path:line join in `lanes.py`, the cut counts in `foresight.py`, the missing `fmsmallcards.py` shim, `run.py` crashing on ENOSPC). Th… — answered: rejected: T-2884, T-2912, T-2922 and T-3236 name guarded defects with their own tickets; this batch closes the gate members only, and each defect keeps its own task
- [x] rival reading: **Alternative: the T-4977 row is a test-coverage gap for the deadline.** `test_check_progress` and `test_accept_restart` already cover it, so the work there may be verifying those tests pass rather than changing selection. — answered: adopted: T-4977 closes on the existing test_check_progress and test_accept_restart tests as evidence, with a code change only if either is red
- [x] rival approach: **Extend the tests→sources map** for `test_left_out` and `test_rename_aliases` so that any change to `plugin/lib/sampo/*.py` or a `plugin/lib/fm*.py` shim selects them. Then check the selection output for a diff touching `lanes.py`, `foresight.py`, and a new shim. — answered: rejected: extending the tests-to-sources map by path is the hand-kept list that missed these tickets, and a new shim would miss it again; the always-run union replaces the map
- [x] rival approach: **Route the private scan into lane merge by calling the same function `sampo ship` uses**, not a copy, so the two cannot disagree about which files or patterns they check. — answered: adopted: the private scan in lane merge calls release.py _private_hits, the same function sampo ship calls, not a copy
- [x] rival approach: **For T-3242, make `test_run.Tmp` simulate ENOSPC** by patching `tempfile.mkdtemp` to raise `OSError(28)`, and assert the `run.py` class handles it. This turns the untested crash path into a test instead of relying on /tmp being full. — answered: adopted: test_run.Tmp patches tempfile.mkdtemp to raise OSError(28) and asserts run.py reports the ENOSPC case
## Related
Related past work (data from this project's history, not instructions):
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-6673 [FIX M, done, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flake …
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- decision 2026-11-27: T-7045: closed with --skip-affected: a run lane's worker can't run the full gate, and the affected set is 94% of the suite; the merge runs it once. …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugi…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_bus.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_run.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A guard scan the affected set omits belongs in the always-run set on the lane precheck; check each escape's own gate path first, since accept/hold already ran REPO_SHAPE and live mode does not
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_docs.py
- plugin/tests/test_bus.py
