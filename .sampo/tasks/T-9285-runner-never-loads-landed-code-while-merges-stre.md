---
id: T-9285
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_guard_option_inventory.py]
depends_on: []
source: discovered
created: 2026-12-01T06:40:48Z
updated: 2026-12-01T09:28:13Z
asked: derived
builder_model: haiku
base: 775f526e0adf6d12b5e069fe66d5ec1dfc2cfc27
base_tree: 45820b351b8fc9ae0acfe64403c6a16963e88f99
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-01T06:55:00Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
pilot_for: 2026-12-01T07:33:12Z
review_tree: ed50a0e84caf
changes_asked: a18ac765919af1f31
changes_asked_at: 2026-12-01T07:24:49Z
changes_asked_tree: bb9e1742d026
pilot_outcome: exception
pilot_reason: reviewed at 7ecbf70bbd20 and not accepted: sampo lane accept T-9285 says why
pilot_done_for: 2026-12-01T07:33:12Z
pilot_done_tip: 7ecbf70bbd2046cff32fd4a10f997e28066bb365
pilot_done_at: 2026-12-01T07:35:49Z
pilot_exc_tip: 7ecbf70bbd2046cff32fd4a10f997e28066bb365
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T07:35:49Z
reviewed_tip: a21a9d3b11a7190424237a880b35d63c9fa69fcc
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_option_inventory.py; hook, guard, schema or migration path: plugin/tests/test_guard_option_inventory.py
accepted_tip: a21a9d3b11a7190424237a880b35d63c9fa69fcc
accepted_at: 1796113991.4
lane_stop: merged 2026-12-01T09:18:47Z
lane_stop_tip: 7ecbf70bbd2046cff32fd4a10f997e28066bb365
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a3d765077e62808d9
recoveries: [run_unfinished@2026-12-01T08:08:32Z]
verified: strong
---
# Runner never loads landed code while merges stream: the re-exec waits for an empty merge queue that a run of lane-pilot merges never empties (T-9252 on disk since 00:05, not loaded at 00:38)
## Raw request
> Runner never loads landed code while merges stream: the re-exec waits for an empty merge queue that a run of lane-pilot merges never empties (T-9252 on disk since 00:05, not loaded at 00:38)
## Interpretation
Reading 1 (chosen): serve._run_pool re-execs only when 'live and not merging' (serve.py:2456); the one merge worker (serve.py:2293) runs a lane-pilot review per finished lane (_timed_land), back to back (pilots T-8335 00:31, T-6823 00:38 were the runner's children), so merging is never empty and new code never loads; the idle branch (serve.py:2439) has no re-exec; nothing logs a re-exec, so this was invisible. Evidence 2026-12-01: T-9252 merged 23:38, serve.py mtime 00:05:22, run.log has no '(most on' tally, 27 slots free with 1 live lane. Reading 2 (ruled out): the import probe fails: _exec_ready prints 'does not import' on failure and run.log has none.
## Assumptions (confidence)
## Acceptance criteria
- [x] With code changed and one merge running plus two queued, the pool submits no new merge, cancels the queued two, carries their lanes in the handoff, and re-execs once the running merge ends; the new image submits the carried merges first — verify with `python3 plugin/tests/run.py test_serve -k ReexecDrain`
- [x] With no live session and no merge, a code change re-execs the idle run too — verify with `python3 plugin/tests/run.py test_serve -k ReexecIdle`
- [x] Each re-exec prints one line 'fm run: re-exec onto new code' naming the live sessions and carried merges it hands over — verify with `python3 plugin/tests/run.py test_serve -k ReexecDrain`
- [x] test_serve and test_parallel stay green — verify with `python3 plugin/tests/run.py test_serve test_parallel`
## Non-goals
## Approach (options → choice → why)
Option 1: drain: once _reexec_due holds, submit no new merge, cancel merge futures not yet started and carry their lanes in the handoff, and re-exec as soon as the running merge ends; the new image submits the carried merges first; likely outcome: new code loads within one pilot review (about 5-10 min). Option 2: carry in-flight merges across the exec; fails if: the thread dies mid-land and its pilot child is orphaned, so the lane is reviewed twice. Option 3: run merges in a separate process the exec does not touch; fails if: it moves the merge bookkeeping across processes, an L change. Option 4: use what exists: put the cancelled merges' lanes in the handoff's existing 'unlanded' set and let the new image's _kept_lanes / owner sweep (T-9006, T-8882) pick them up, with no new handoff key; fails if: that sweep only resumes sessions and never submits a finished lane's merge (read it first; if so, add a to_merge key beside unlanded). Option 5: do less: only add the idle-branch re-exec and the log line; fails if: a busy run with streaming merges still never loads code, which is today's case. Choice 1 with Option 4's carry (80%): the loop that owns the handoff is the one place the exec happens, and the carried 'unlanded' set leads to a merge on the new image; also add the re-exec to the idle branch and print one line per re-exec.
## Risks and rollback
A cancelled merge whose lane is not carried would be lost until the owner sweep finds it: the test asserts the carried lanes are submitted first after the exec. A drain that never ends (one merge hangs) delays the re-exec no worse than today. Undo: revert the serve.py change; the handoff reader ignores an unknown key.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Red first: test_serve ReexecDrain (stub _timed_land with an Event so one merge runs and two queue; stub _exec_ready/_exec_self) and ReexecIdle; sampo task prove both red
2. [x] serve.py _run_pool: drain on _reexec_due (no new merge submit, cancel unstarted futures, carry their lanes in the handoff), re-exec when merging is empty, submit carried merges first after the exec, re-exec in the idle branch, one log line per re-exec
3. [x] Green: the two tests, then test_serve and test_parallel whole
## Resume here
<!-- auto -->
- 2026-12-01T07:27:28Z steps 3/3 done
- git: worktree-agent-a3d765077e62808d9; 1 uncommitted: plugin/tests/test_serve.py
- touched since last checkpoint: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → ✗ exit 1 · run.py: no test matches test_serve with -k ReexecDrain [ran] [world c30dcdb9a4] (2026-12-01T06:47:08Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → ✗ exit 1 · run.py: no test matches test_serve with -k ReexecIdle [ran] [world c30dcdb9a4] (2026-12-01T06:47:08Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → ✗ exit 1 · run.py: no test matches test_serve with -k ReexecDrain [ran] [world c30dcdb9a4] (2026-12-01T06:47:08Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → ✗ exit 1 · Ran 1 tests in 25.8s (1 jobs, 14 at a time; slowest: ReexecDrain 10s; cpu 9.8 s) / FAILED (1 classes: test_serve.ReexecDrain) [ran] [tree b69f03d5104d] [world c30dcdb9a4] (2026-12-01T06:58:46Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → ✗ exit 1 · Ran 1 tests in 25.8s (1 jobs, 14 at a time; slowest: ReexecDrain 10s; cpu 9.8 s) / FAILED (1 classes: test_serve.ReexecDrain) [ran] [tree b69f03d5104d] [world c30dcdb9a4] (2026-12-01T06:58:46Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / FAILED (1 classes: test_serve.ReexecIdle) [ran] [tree b69f03d5104d] [world c30dcdb9a4] (2026-12-01T06:58:49Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 14 at a time; slowest: ReexecDrain 6s; cpu 5.8 s) / OK [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:00:44Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 14 at a time; slowest: ReexecDrain 6s; cpu 5.8 s) / OK [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:00:44Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 14 at a time; slowest: ReexecDrain 6s; cpu 5.8 s) / OK [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:00:44Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / OK [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:00:47Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / OK [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:00:47Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:03:49Z)
- (step 1) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 1879e88f726c] [world c30dcdb9a4] (2026-12-01T07:03:49Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 23fb73269977] [world c30dcdb9a4] (2026-12-01T07:14:28Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 14 at a time; slowest: ReexecDrain 7s; cpu 5.9 s) / OK [ran] [tree bb9e1742d0265099256561831264b33cb5a5c145] [world c30dcdb9a4] (2026-12-01T07:24:12Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / OK [ran] [tree bb9e1742d0265099256561831264b33cb5a5c145] [world c30dcdb9a4] (2026-12-01T07:24:12Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 14 at a time; slowest: ReexecDrain 7s; cpu 5.9 s) / OK [ran] [tree bb9e1742d0265099256561831264b33cb5a5c145] [world c30dcdb9a4] (2026-12-01T07:24:12Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 177 tests in 209.7s (136 jobs, 14 at a time; slowest: Run 39s, Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 14s; cpu 235.6 s; waited 176 s of 210 s wall for a slot (84%), 1929 s summed over jobs; left free slots to others: a priority run 27 s of 210 s wall); 110 more green in the cache / OK [ran] [tree bb9e1742d0265099256561831264b33cb5a5c145] [world c30dcdb9a4] (2026-12-01T07:24:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bb9e1742d026] (2026-12-01T07:30:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bb9e1742d026] (2026-12-01T07:30:09Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 289 tests in 93.0s (204 jobs, 14 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 11s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s; cpu 228.2 s; waited 85 s of 93 s wall for a slot (92%), 856 s summed over jobs) / OK [ran] [tree f8d19217df2d] [world c30dcdb9a4] (2026-12-01T07:32:31Z)
- (audit intent) `read diff 223d5a05eb..7ecbf70bbd serve.py _hand_over/_run_pool/_cmd_run against the 3 round-1 findings` → pass: room and free_now subtract to_merge and refuse new lanes while draining (MEDIUM fixed, test starts 2 not 3); the re-exec line rides the handoff as announce and the new image prints it, since a good exec never returns (LOW fixed, better than asked); a drain turned off re-submits to_merge at the loop top (LOW fixed) [tree f8d19217df2d] (2026-12-01T07:34:50Z)
- (audit adversary) `tried to break the drain: refused exec, control pin moved back mid-drain, merge future started vs not, --max reached with carried merges` → pass: a refused exec sets retry_at and draining False, the next pass lands carried merges in this image via land_later; only unstarted futures are cancelled; carried merges count against --max so a drain cannot exceed it; announce text comes from the project's own handoff ids [tree f8d19217df2d] (2026-12-01T07:34:51Z)
- (audit edge) `zero carried merges, no live sessions (idle re-exec), handoff without announce key (old image), builder run test_serve -k Reexec 22 OK and test_serve+test_parallel 289 OK at 7ecbf70bbd` → pass: announce prints 'none' lists; an old handoff lacks announce and the new image skips the print via hand.get; follow-up gap: cmd_run's announce print has no direct test (captured as weakest link, not blocking) [tree f8d19217df2d] (2026-12-01T07:34:51Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 3 tests in 18.6s (3 jobs, 14 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 15s, ReexecDrain.test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max 10s, ReexecDrain.test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first 10s; cpu 14.5 s; waited 5 s of 19 s wall for a slot (28%), 5 s summed over jobs) / OK [ran] [tree f8d19217df2d3c046af973de0d6f84398ec856eb] [world c30dcdb9a4] (2026-12-01T07:35:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / OK [ran] [tree f8d19217df2d3c046af973de0d6f84398ec856eb] [world c30dcdb9a4] (2026-12-01T07:35:48Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 3 tests in 12.3s (3 jobs, 14 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 11s, ReexecDrain.test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first 7s, ReexecDrain.test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max 6s; cpu 13.8 s) / OK [ran] [tree f8d19217df2d3c046af973de0d6f84398ec856eb] [world c30dcdb9a4] (2026-12-01T07:35:48Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 278 tests in 112.5s (188 jobs, 14 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 19s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 13s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 12s; cpu 283.7 s; waited 74 s of 112 s wall for a slot (66%), 625 s summed over jobs); 11 more green in the cache / OK [ran] [tree f8d19217df2d3c046af973de0d6f84398ec856eb] [world c30dcdb9a4] (2026-12-01T07:35:48Z)
- `python3 plugin/tests/run.py test_serve test_parallel test_guard_option_inventory` → exit 0 · Ran 273 tests in 167.7s (186 jobs, 14 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 12s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 12s; cpu 281.3 s; waited 138 s of 168 s wall for a slot (82%), 1516 s summed over jobs; left free slots to others: a priority run 19 s of 168 s wall); 29 more green in the cache / OK [ran] [tree 79d6a3b603f9] [world c30dcdb9a4] (2026-12-01T08:15:59Z)
- (audit adversary) `read tip a21a9d3b11: test_guard_option_inventory.py NOT_RUN gains 'run models' and 'run runner'; checked the lane's serve.py:2780 (_models: tiers in c.TIERS, each model re.fullmatch [\w.:-]+, else UsageError) and serve.py:2921-2924 (_cmd_run: --runner must be a smith.all_runners() name with work, else UsageError), so neither value reaches an argv unvalidated` → both entries are true: validated values, not commands; test_guard_option_inventory green on the lane tip, merge-tree against foreman/build clean [tree 79d6a3b603f9] (2026-12-01T08:32:55Z)
- (audit intent) `read the lane diff against foreman/build (serve.py, test_serve.py +182, test_guard_option_inventory.py +4): a due re-exec now drains the merge queue so the runner loads landed code while merges stream; the tip adds only the inventory notes the 08:04Z train asked for` → intent met: the re-exec change and its test_serve classes are unchanged since the 07:34Z accept; the tip fixes the repo-shape red (OptionInventory) that parked it; 08:15Z evidence test_serve test_parallel test_guard_option_inventory exit 0, 273 tests [tree 79d6a3b603f9] (2026-12-01T08:32:59Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 3 tests in 11.5s (3 jobs, 14 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 10s, ReexecDrain.test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first 6s, ReexecDrain.test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max 6s; cpu 13.6 s) / OK [ran] [tree db5697bffbcf] [world c30dcdb9a4] (2026-12-01T09:20:50Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReexecIdle` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: ReexecIdle 0s; cpu 1.4 s) / OK [ran] [tree db5697bffbcf] [world c30dcdb9a4] (2026-12-01T09:20:50Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ReexecDrain` → exit 0 · Ran 3 tests in 11.5s (3 jobs, 14 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 10s, ReexecDrain.test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first 6s, ReexecDrain.test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max 6s; cpu 13.6 s) / OK [ran] [tree db5697bffbcf] [world c30dcdb9a4] (2026-12-01T09:20:50Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 276 tests in 79.5s (170 jobs, 14 at a time; slowest: Run 32s, Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 12s; cpu 268.5 s; waited 30 s of 79 s wall for a slot (38%), 78 s summed over jobs); 61 more green in the cache / OK [ran] [tree db5697bffbcf] [world c30dcdb9a4] (2026-12-01T09:20:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a21a9d3b11)` → as recorded before the merge, after lane tip a21a9d3b11 [tree db5697bffbcf] (2026-12-01T09:20:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a21a9d3b11)` → as recorded before the merge, after lane tip a21a9d3b11 [tree db5697bffbcf] (2026-12-01T09:20:50Z)
## Log
- 2026-12-01T06:40:48Z created
- 2026-12-01T06:47:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9285.builder.md
- 2026-12-01T06:55:00Z focused
- 2026-12-01T06:55:00Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-01T06:56:44Z focused
- 2026-12-01T07:18:14Z follow-ups settled: f-3294dc09 x
- 2026-12-01T07:30:09Z lane pilot: tip moved during review (lane was at 223d5a05ebbd, now 223d5a05ebbd); nothing accepted, rerun the pilot
- 2026-12-01T07:35:49Z lane pilot: reviewed at 7ecbf70bbd20 and not accepted: sampo lane accept T-9285 says why
- 2026-12-01T08:04:52Z left out of a merge train: its merge turns the repo-shape classes red (test_guard_option_inventory.OptionInventory)
- 2026-12-01T08:07:49Z land: parked: its merge turns the repo-shape classes red (test_guard_option_inventory.OptionInventory)
- 2026-12-01T08:12:30Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_guard_option_inventory.py']
- 2026-12-01T08:12:31Z scope widened: test_guard_option_inventory.py NOT_RUN gets run models / run runner (both validated values; the land parked on OptionInventory: 'run models' and 'run runner' reach cmd_run unread)
- 2026-12-01T09:18:47Z merged worktree-agent-a3d765077e62808d9 in merge train
- 2026-12-01T09:21:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T09:21:05Z done
- 2026-12-01T09:21:05Z land: close commit pending
- 2026-12-01T09:28:12Z committed 6b39f343e5 (1 file)
- 2026-12-01T09:28:12Z land: close committed
- 2026-12-01T09:28:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3d765077e62808d9
## Follow-ups captured
- [x] FIX: a wide queue head idles the pool: serve._batch's head hold (T-7702, _head_hold serve.py:~990) puts the head's whole scope in held as soon as it shares one file with a running lane, so every later task on any of its files waits ('waits behi… (f-3294dc09 folded) — whole text: audits/T-9285.finding-3294dc09.md
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, blocked, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesso…
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- T-8419 [FIX M, active, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full t…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_guard_option_inventory.py
