---
id: T-5517
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T02:19:35Z
updated: 2026-12-03T17:05:03Z
builder_model: haiku
base: d21839b567196f80f2b4c9a9c62e72933746a66c
base_tree: c24ff3b0c7e3cdbd5c551ad5dce0e359040b62fa
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-22T02:56:51Z
plan0_scope: []
reviewed_tip: ee4c157bd98a8be853d2a59d2bf2641188af3cff
accepted_at: 1795317151.5
builder_returned: 2026-11-22T03:12:16Z
lane_stop: merged 2026-11-22T03:18:47Z
verified: strong
---
# FIX: sampo task evidence for a task held by a lane runs its command in the main checkout…
## Raw request
> FIX: sampo task evidence for a task held by a lane runs its command in the main checkout when called from there, so it records the trunk's result as the lane's: T-5506's ran main's tree and failed on the very classes the lane fixed, and T-5511's recorded green on main's unchanged tree (a false green). Evidence for a lane-held task runs in its lane folder (or refuses, naming it); the same for task prove and check --evidence
## Interpretation
1. The user wants evidence to prove the code it claims to: sampo task evidence --run for a task held by a lane runs its command in p.root, the folder it was called from (cli.py:1001 _repeat_runs(p.root, ...), tree from worktree_id(p.root)), so called from the main checkout it records trunk's result as the lane's. T-5506 recorded red on the very classes the lane fixed; T-5511 recorded a false green on trunk's unchanged tree. task prove already reads the lane (T-3940, cli.py:3519-3525). Done when evidence --run and check --evidence for a task whose meta lane is a live worktree with an unmerged branch run in that lane, record the lane's tree, and say where they ran.
2. A stricter reading, refuse and name the lane: rejected, a refusal costs the caller a turn to re-run the same command with a cd; running it there is what the caller meant.
## Assumptions (confidence)
## Acceptance criteria
- [x] evidence --run for a lane-held task called from the main checkout runs in the lane and records the lane's tree — verify with `python3 plugin/tests/run.py test_evidence_lane`
- [x] a merged or laneless task still runs in the caller's folder; prove keeps its T-3940 behaviour — verify with `python3 plugin/tests/run.py test_evidence_lane test_prove_lane`
## Non-goals
## Approach (options → choice → why)
1) Run where the task lives: one helper task_root(p, b) returning the lane folder when b.meta lane is a directory and lane_branch is not merged into HEAD (the T-3940 test, moved out of task_prove so prove uses it too), else p.root; evidence --run, --repeat, --background and check --evidence use it for the run folder and worktree_id; the recorded result says 'ran in lane <rel>' when it differs from p.root. Fails if a lane is dirty (then evidence runs the lane's working tree, which is what the builder is testing, unlike prove which needs the commit; kept).
2) refuse with the lane named: rejected above (a wasted turn each time).
3) set cwd only in _repeat_runs: misses worktree_id and --background, so the tree stamp still says trunk.
Choice 1 (85%): one helper shared with prove; each caller passes its root.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_evidence_lane: a repo plus a lane worktree whose file differs; evidence from main runs the lane's (red then green as the lane changes); a merged lane runs in main; see it fail
2. [x] task_root helper from task_prove's T-3940 block; evidence (run, repeat, background) and check --evidence use it; prove calls it
3. [x] run the criteria and test_prove_lane, test_evidence_background narrowly
## Resume here
## Docs impact
none: no doc names where evidence runs
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane 2>&1 | tail -40` → exit 0 · Ran 7 tests in 14.9s (7 jobs, 16 at a time; slowest: EvidenceLane.test_a_laneless_task_runs_in_the_callers_folder 1s, EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane 1s, EvidenceLane.test_the_lanes_own_working_tree_decides_red_then_green 1s; cpu 11.2 s) / OK [ran] [tree e4db00e0a695] [world c30dcdb9a4] (2026-11-22T02:59:39Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane 2>&1 | tail -40` → exit 0 · Ran 7 tests in 14.9s (7 jobs, 16 at a time; slowest: EvidenceLane.test_a_laneless_task_runs_in_the_callers_folder 1s, EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane 1s, EvidenceLane.test_the_lanes_own_working_tree_decides_red_then_green 1s; cpu 11.2 s) / OK [ran] [tree e4db00e0a695] [world c30dcdb9a4] (2026-11-22T02:59:39Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background test_evidence_quality test_evidence_tail test_auto_evidence 2>&1 | tail -30` → exit 0 · Ran 57 tests in 23.3s (26 jobs, 16 at a time; slowest: Background 6s, EvidenceLane 5s, Bench.test_medians_before_and_after_are_recorded_and_finish_accepts_them 3s; cpu 29.2 s; waited 6 s of 23 s wall for a slot (26%), 51 s summed over jobs) / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:00:07Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background test_evidence_quality test_evidence_tail test_auto_evidence 2>&1 | tail -30` → exit 0 · Ran 57 tests in 23.3s (26 jobs, 16 at a time; slowest: Background 6s, EvidenceLane 5s, Bench.test_medians_before_and_after_are_recorded_and_finish_accepts_them 3s; cpu 29.2 s; waited 6 s of 23 s wall for a slot (26%), 51 s summed over jobs) / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:00:07Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background test_evidence_quality test_evidence_tail test_auto_evidence 2>&1 | tail -30` → exit 0 · Ran 57 tests in 23.3s (26 jobs, 16 at a time; slowest: Background 6s, EvidenceLane 5s, Bench.test_medians_before_and_after_are_recorded_and_finish_accepts_them 3s; cpu 29.2 s; waited 6 s of 23 s wall for a slot (26%), 51 s summed over jobs) / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:00:07Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_lane` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 8 more green in the cache / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:01:18Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_lane test_prove_lane` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 12 more green in the cache / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:01:23Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 18 more green in the cache / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:01:32Z)
- `python3 plugin/tests/run.py test_evidence_lane` → ✗ exit 1 · Ran 8 tests in 11.5s (1 jobs, 16 at a time; slowest: EvidenceLane 2s; cpu 8.2 s) / FAILED (1 classes: test_evidence_lane.EvidenceLane) (start tree + this task's tests) [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:01:48Z)
- `python3 plugin/tests/run.py test_evidence_lane` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 8 more green in the cache / OK [ran] [tree 3224d67a8036] [world c30dcdb9a4] (2026-11-22T03:01:48Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane 2>&1 | grep -v "^$" | head -50` → ✗ exit 1 · Ran 12 tests in 26.5s (1 jobs, 16 at a time; slowest: EvidenceLane 9s; cpu 8.5 s) / FAILED (1 classes: test_evidence_lane.EvidenceLane) [ran] [tree ce2798cce837] [world c30dcdb9a4] (2026-11-22T03:06:33Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 22 tests in 28.1s (19 jobs, 16 at a time; slowest: ProveLane 2s, Background.test_wait_gives_124_while_it_runs_then_the_result 2s, Background.test_it_returns_before_the_run_ends_and_wait_prints_the_recorded_pass 1s; cpu 18.2 s; waited 14 s of 28 s wall for a slot (50%), 162 s summed over jobs) / OK [ran] [tree 331c6cd29e5b] [world c30dcdb9a4] (2026-11-22T03:07:35Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 22 tests in 28.1s (19 jobs, 16 at a time; slowest: ProveLane 2s, Background.test_wait_gives_124_while_it_runs_then_the_result 2s, Background.test_it_returns_before_the_run_ends_and_wait_prints_the_recorded_pass 1s; cpu 18.2 s; waited 14 s of 28 s wall for a slot (50%), 162 s summed over jobs) / OK [ran] [tree 331c6cd29e5b] [world c30dcdb9a4] (2026-11-22T03:07:35Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 22 more green in the cache / OK [ran] [tree 331c6cd29e5b] [world c30dcdb9a4] (2026-11-22T03:07:51Z)
- `python3 plugin/tests/run.py test_evidence_lane` → ✗ exit 1 · Ran 12 tests in 24.1s (12 jobs, 16 at a time; slowest: EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane 1s, EvidenceLane.test_a_background_ … lane.EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane, test_evidence_lane.EvidenceLane.test_a_background_run_from_main_stamps_the_lanes_tree, test_evidence_lane.EvidenceLane.test_a_run_file_from_main_runs_and_is_judged_as_the_lanes_copy, test_evidence_lane.EvidenceLane.test_from_the_main_checkout_it_runs_the_lanes_files_and_stamps_the_lanes_tree, test_evidence_lane.EvidenceLane.test_an_audit_from_main_stamps_the_lanes_tree, +3 more) (start tree + this task's tests) [ran] [tree 331c6cd29e5b] [world c30dcdb9a4] (2026-11-22T03:08:24Z)
- `python3 plugin/tests/run.py test_evidence_lane` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 12 more green in the cache / OK [ran] [tree 331c6cd29e5b] [world c30dcdb9a4] (2026-11-22T03:08:24Z)
- (audit intent) `fm-reviewer read the diff foreman/build...41fecbfe8 for this lens; the lead re-read the fix commit` → approve: evidence, repeat, background, check --evidence, audit and done use task_root; merged and laneless fall back [tree 331c6cd29e5b] (2026-11-22T03:08:52Z)
- (audit adversary) `fm-reviewer read the diff foreman/build...41fecbfe8 for this lens; the lead re-read the fix commit` → approve: the MEDIUM (--run-file judged on main, run in the lane) fixed in 41fecbfe8: resolve, contain, normalize and guard all use the run folder, with two tests [tree 331c6cd29e5b] (2026-11-22T03:08:53Z)
- (audit edge) `fm-reviewer read the diff foreman/build...41fecbfe8 for this lens; the lead re-read the fix commit` → approve: a leftover non-worktree folder is no lane (.git required, tested); merged, missing branch and missing folder fall back [tree 331c6cd29e5b] (2026-11-22T03:08:53Z)
- (audit operator) `fm-reviewer read the diff foreman/build...41fecbfe8 for this lens; the lead re-read the fix commit` → approve: one or two git merge-base calls per verb; --bench captured on T-5517's log [tree 331c6cd29e5b] (2026-11-22T03:08:53Z)
- (audit maintainer) `fm-reviewer read the diff foreman/build...41fecbfe8 for this lens; the lead re-read the fix commit` → approve: one helper shared by prove, evidence, check, audit and done; tests per path [tree 331c6cd29e5b] (2026-11-22T03:08:53Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_evidence_lane 2>&1 | grep -v "^$" | tail -6` → exit 0 · Ran 13 tests in 19.1s (13 jobs, 16 at a time; slowest: EvidenceLane.test_a_background_run_from_main_stamps_the_lanes_tree 1s, EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane 1s, EvidenceLane.test_a_run_file_named_by_its_lane_path_is_accepted_from_main 1s; cpu 14.1 s; waited 8 s of 19 s wall for a slot (40%), 50 s summed over jobs) / OK [ran] [tree 59be030673c8] [world c30dcdb9a4] (2026-11-22T03:11:17Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_lane test_prove_lane test_evidence_background` → exit 0 · Ran 10 tests in 18.4s (7 jobs, 16 at a time; slowest: ProveLane 2s, Background.test_wait_gives_124_while_it_runs_then_the_result 2s, Background.test_it_returns_before_the_run_ends_and_wait_prints_the_recorded_pass 1s; cpu 11.6 s; waited 7 s of 18 s wall for a slot (40%), 23 s summed over jobs); 13 more green in the cache / OK [ran] [tree 59be030673c8] [world c30dcdb9a4] (2026-11-22T03:11:39Z)
- `python3 plugin/tests/run.py test_evidence_lane` → ✗ exit 1 · Ran 13 tests in 24.8s (13 jobs, 16 at a time; slowest: EvidenceLane.test_a_background_run_from_main_stamps_the_lanes_tree 1s, EvidenceLane.test_check_ … idenceLane.test_a_background_run_from_main_stamps_the_lanes_tree, test_evidence_lane.EvidenceLane.test_check_evidence_runs_the_gates_in_the_lane, test_evidence_lane.EvidenceLane.test_a_run_file_named_by_its_lane_path_is_accepted_from_main, test_evidence_lane.EvidenceLane.test_the_lanes_own_working_tree_decides_red_then_green, test_evidence_lane.EvidenceLane.test_from_the_main_checkout_it_runs_the_lanes_files_and_stamps_the_lanes_tree, +4 more) (start tree + this task's tests) [ran] [tree 59be030673c8] [world c30dcdb9a4] (2026-11-22T03:12:12Z)
- `python3 plugin/tests/run.py test_evidence_lane` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 13 more green in the cache / OK [ran] [tree 59be030673c8] [world c30dcdb9a4] (2026-11-22T03:12:12Z)
- (audit adversary) `lead read ee4c157bd (the security review's symlink finding)` → approve: the remapped path is realpath'd before the containment check; a lane script linking outside is refused (tested red then green) [tree 59be030673c8] (2026-11-22T03:12:29Z)
- (audit intent) `fm-reviewer review plus the lead's read of 41fecbfe8 and ee4c157bd` → approve: all review and security findings fixed [tree 59be030673c8] (2026-11-22T03:12:29Z)
- (audit edge) `lead read ee4c157bd` → approve: link-out refused; lane-path and main-path forms both map to the lane copy [tree 59be030673c8] (2026-11-22T03:12:29Z)
- (audit operator) `lead read ee4c157bd` → approve: one realpath per --run-file [tree 59be030673c8] (2026-11-22T03:12:30Z)
- (audit maintainer) `lead read ee4c157bd` → approve: one-line change beside its sibling check, with a test [tree 59be030673c8] (2026-11-22T03:12:30Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_lane` → exit 0 · Ran 13 tests in 16.6s (1 jobs, 16 at a time; slowest: EvidenceLane 6s; cpu 12.2 s) / OK [ran] [tree c157f5a4edca] [world c30dcdb9a4] (2026-11-22T03:19:27Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_lane test_prove_lane` → exit 0 · Ran 4 tests in 12.1s (1 jobs, 16 at a time; slowest: ProveLane 2s; cpu 9.7 s); 13 more green in the cache / OK [ran] [tree c157f5a4edca] [world c30dcdb9a4] (2026-11-22T03:19:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ee4c157bd)` → as recorded before the merge, after lane tip ee4c157bd [tree c157f5a4edca] (2026-11-22T03:19:27Z)
## Log
- 2026-11-22T02:19:35Z created
- 2026-11-22T02:53:41Z set tier=S
- 2026-11-22T02:53:46Z planned: it has criteria and steps
- 2026-11-22T02:53:48Z plan: files it changes: plugin/lib/sampo/cli.py, plugin/tests/test_evidence_lane.py
- 2026-11-22T02:56:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5517.builder.md
- 2026-11-22T02:56:51Z focused
- 2026-11-22T02:56:51Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-22T03:02:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T03:05:38Z folded in from a discovered capture: sampo task evidence --bench for a lane-held task called from the main checkout times trunk's tree, not the lane's (_bench uses p.root; found by T-5517's builder and reviewer): use T-5517's task_root for the bench's start and current trees (f-d0ffa3d4)
- 2026-11-22T03:08:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T03:10:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T03:12:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T03:18:47Z merged worktree-agent-ad9aaeaa63db767b0 in merge train
- 2026-11-22T03:19:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:19:40Z done
- 2026-11-22T03:19:48Z committed 6356020ff (1 file)
- 2026-11-22T03:19:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad9aaeaa63db767b0
- 2026-12-03T17:05:03Z not reverted: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_release.PushHold, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on b6e5249e9's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-4340 [FIX M, done, 3 steps] FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the… — lesson: A guard that reads state keyed by the calle…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-11-16: [outward] Ship trunk to the public main (22nd renewal of the publish grant on T-4581, under the user's standing full-auto request): it carries the C…
## Close fields
CHANGELOG: sampo task evidence, check --evidence, task audit and task done for a task a lane holds now run and stamp in that lane wherever they are called from, a --run-file is judged on the lane's copy with links out of the lane refused, and a leftover non-worktree folder is no lane (T-5517).
TITLE: Evidence, audit and done for a lane-held task use its lane (T-5517)
LESSON: When a verb's root moves, move every use of it together (read, contain, judge, run, stamp), and resolve a path rewritten into another root again before containing it.
NUMBERS: none: a behaviour fix, no metric moves
DOCS: none: no doc names where evidence runs
WHY-NOT-CAUGHT: none: no test ran evidence, --run-file or audit from the main checkout for a lane-held task.
## Measurements
none: a behaviour fix, no metric moves
## Why not caught
none: no test ran evidence, --run-file or audit from the main checkout for a lane-held task.
## Lessons
- When a verb's root moves, move every use of it together (read, contain, judge, run, stamp), and resolve a path rewritten into another root again before containing it.
## Files touched
- plugin/tests/test_evidence_lane.py
- plugin/lib/sampo/cli.py
