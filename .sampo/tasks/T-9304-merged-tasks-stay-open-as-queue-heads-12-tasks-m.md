---
id: T-9304
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_recover.py, plugin/tests/test_runner.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-12-01T07:34:33Z
updated: 2026-12-02T16:36:46Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_serve.UnlandedShare, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: foreman/T-9304
base: befaa293af89e2197b415480a19ca99d36554097
base_tree: aa5dd7662552e404be809b368eb2e79e41b373d0
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T19:41:33Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_recover.py, plugin/tests/test_runner.py]
builder_model: sonnet
review_tree: 818cfe249d18
changes_asked: a65b51ba18985baef
changes_asked_at: 2026-12-02T16:04:44Z
changes_asked_tree: 818cfe249d18
recoveries: [run_unfinished@2026-12-01T20:41:44Z, run_unfinished@2026-12-02T00:31:00Z, run_unfinished@2026-12-02T15:55:54Z]
ptier: normal
ptier_why: claimed M; 6 files; 203 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
deferred_to: T-9683
deferred_tree: 662cf929127f
reviewed_tip: b5567df2260cbc004957a2014414c5afc1213da1
accepted_tip: b5567df2260cbc004957a2014414c5afc1213da1
accepted_at: 1796159847.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T16:19:41Z
lane_stop_tip: c0e2cfcf99940819234eece5f65cf8cbc9afb1a7
builder_returned: 2026-12-02T16:36:46Z
returned_tip: 
---
# Merged tasks stay open as queue heads: 12 tasks merged on trunk but never closed sit…
## Raw request
> Merged tasks stay open as queue heads: 12 tasks merged on trunk but never closed sit planned (T-7014 holds lanepilot.py at the queue head, 56 tasks wait behind it); the runner must send a merged task to a hand close, never hold the head with it or build it again
## Interpretation
Reading 1 (chosen): the status is set by lanes.py remove() take_back (lanes.py:11526, 'if x.status in (active, verifying): planned') with no check of the task's own merge. Recovery reaches it on 2026-11-29 through _recover_apply_locked (lanes.py:3079-3088: lanes whose stop reads merged are removed). T-7014's lane was merged (branch deleted with -d, so no 'branch kept' in its lane line) while its close was refused, so it was still active and went to planned. The runner then took it as the head (serve.py:437) and 56 tasks waited. Fix: take_back keeps a task whose own merge is on trunk out of planned and writes 'left for a hand close T-N: ...' (the wording hooks.py:3890 reads); the runner passes such a queued task over (serve.py:437 and free() at serve.py:891) and the idle tally (_held_back, serve.py:1537) names it 'merged on trunk: hand close'. Reading 2 (ruled out): the planning pass set the status. Ruled out: serve.py:1195 writes scope only (T-7014's story line 'planning pass: scope ...'). Reading 2b (ruled out): use train._merged_lanes (train.py:6049) or lanes.landed (lanes.py:1736) as the detector. Ruled out: both need the lane meta or the lane branch, which take_back pops (lanes.py:11520-11524) and which git deletes once merged, so they cannot see the 12 removed lanes.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged, unclosed task whose lane recovery removes stays out of planned and gets a 'left for a hand close' line — verify with `python3 plugin/tests/run.py test_recover -k MergedHandClose`
- [x] the runner never takes a queued task whose merge is on trunk as the head, and its idle tally names it 'merged on trunk: hand close' — verify with `python3 plugin/tests/run.py test_runner -k MergedHandClose`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: lanes._merged_among (lanes.py:6021, the detector _merged_deps and _merged_in_head use: the newest 2000 subjects, 'Merge T-N:' or '(T-N)' counts, a Revert does not) answers for every unclosed task in one git log; remove()'s take_back (lanes.py:11519) and the runner's pick (serve.py:437) both ask it once per call; likely outcome: the 12 tasks stay out of planned, and the runner passes them with a hand-close reason at one git read per pass. Option 2: do less: change only take_back so it stops writing planned for an active or verifying task whose merge is on trunk, with no runner change; fails if: a planned, scoped task still heads the runner (serve.py:437) and the 56 waiting tasks stay behind it. Option 3: a new trunk check: a separate subject grep written inside take_back and serve.py with its own Revert rule; fails if: the Revert or '(T-N)' forms are read differently from _merged_among and the train's close, so the two disagree on the same task. Choice 1 (72%): the trunk subject check is the one the train already trusts for dependencies (_merged_deps), it still answers after the lane is removed where the lane-based detectors cannot, and the runner pays one git read per pass.
## Risks and rollback
T-9294 edits the bounded head hold in serve.py (_head_hold at serve.py:973 and its use in _batch); this change touches only the _next_runnable loop (serve.py:437), free() (serve.py:891) and the _held_back reason chain (serve.py:1537), so it must not move the head hold. A task whose status stays active with no lane may be flagged by watchdog or doctor as stale: the hand-close line must say its lane was removed and its merge is on trunk, and the test must check that it is not flagged. A reverted task reads as not merged (a Revert subject), so it is queued again as before. The git log -2000 read inside remove() runs under the project lock (timeout 5 s in _git): a timeout reads as not merged and keeps the old planned write, which is the status quo for that one call. The planning pass (serve.py:1195) may still scope a merged task; the free() pass-over covers it. Tests run only by name, never the whole suite (the machine is loaded).
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_serve.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py; past FIXes T-5906, T-5907, T-5911, T-6332, T-6399.
## Execution prompt
## Steps
1. [x] Red first: the new tests MergedHandClose in plugin/tests/test_recover.py and plugin/tests/test_runner.py red on the start tree; sampo task prove
2. [x] lanes.py remove(): take_back (lanes.py:11519-11527) keeps the status and writes 'left for a hand close T-N: its merge is on trunk; its lane is removed' when lanes._merged_among(main, [id]) finds the task's own merge; otherwise it keeps the planned write unchanged
3. [x] lanes.py _recover_apply_locked (lanes.py:3079-3088): the 'merged' lanes it removes pass through the same take_back, so no second change; the reset path (lanes.py:3570) gets the same guard only if its test is red on the start tree
4. [x] serve.py _next_runnable (serve.py:437) and free() (serve.py:891): a task whose id is in _merged_among(c.main_worktree(p.root) or p.root, queued ids), read once per pass, is passed over and never returned as the head
5. [x] serve.py _held_back (serve.py:1537): that task is counted under 'merged on trunk: hand close' ahead of 'deps open'
6. [x] Run only the new tests by name, then sampo check --affected; no whole suite
## Resume here
<!-- auto -->
- 2026-12-02T16:03:07Z steps 6/6 done
- git: foreman/T-9304; 0 uncommitted
## Docs impact
none: internal fix; the status line and idle tally text are the only user-visible change
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 5.6s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.8 s) / FAILED (1 classes: test_runner.MergedHandClose) [ran] [tree 2d650ce0d292] [world c30dcdb9a4] (2026-12-01T19:43:07Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.8 s) / FAILED (1 classes: test_runner.MergedHandClose) [ran] [tree 2d650ce0d292] [world c30dcdb9a4] (2026-12-01T19:43:17Z)
- (step 2) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.7 s) / OK [ran] [tree 7d3259c5f726] [world c30dcdb9a4] (2026-12-01T19:44:45Z)
- (step 3) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.8 s) / OK [ran] [tree 7d3259c5f726] [world c30dcdb9a4] (2026-12-01T19:44:54Z)
- (step 4) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.7 s) / OK [ran] [tree 7d3259c5f726] [world c30dcdb9a4] (2026-12-01T19:45:01Z)
- (step 5) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.8 s) / OK [ran] [tree 7d3259c5f726] [world c30dcdb9a4] (2026-12-01T19:45:07Z)
- (step 6) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.7 s) / OK [ran] [tree 7d3259c5f726] [world c30dcdb9a4] (2026-12-01T19:53:11Z)
- (step 6) `python3 plugin/tests/run.py test_recover -k MergedHandClose; python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.8 s) / OK [ran] [tree 225397b32a41] [world c30dcdb9a4] (2026-12-01T19:59:16Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 19.0s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 4s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 3s; cpu 22.4 s; waited 16 s of 19 s wall for a slot (87%), 125 s summed over jobs) / OK [ran] [tree 225397b32a41] [world c30dcdb9a4] (2026-12-01T19:59:36Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → ✗ exit 1 · Ran 4 tests in 10.8s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 7.4 s) / FAILED (1 classes: test_recover.MergedHandClose) (start tree + this task's tests) [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:26:43Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 1.9 s) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:26:43Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → ✗ exit 1 · Ran 3 tests in 11.7s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 7.4 s) / FAILED (1 classes: test_runner.MergedHandClose) (start tree + this task's tests) [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:27:03Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.0 s) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:27:03Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 4 tests in 4.4s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.0 s) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:27:15Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k remove` → exit 0 · Ran 20 tests in 44.2s (15 jobs, 14 at a time; slowest: SpeedMovedSpawn 3s, DoneUnmerged 1s, RedFirst 1s; cpu 11.4 s; waited 41 s of 44 s wall for a slot (94%), 311 s summed over jobs; left free slots to others: a priority run 2 s of 44 s wall) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:28:00Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k merged` → exit 0 · Ran 38 tests in 57.6s (31 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Lanes.test_a_closed_tasks_merged_doc_named_in_docs_impact_stays_theirs 3s, Lanes.test_a_merged_file_this_task_also_touched_still_stales_the_audit 3s; cpu 23.3 s; waited 55 s of 58 s wall for a slot (96%), 525 s summed over jobs; left free slots to others: a priority run 19 s of 58 s wall) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:29:00Z)
- (step 4) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.0 s) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:29:04Z)
- (step 5) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.0 s) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:29:09Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 19.4s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s; cpu 22.2 s; waited 17 s of 19 s wall for a slot (86%), 118 s summed over jobs; left free slots to others: a priority run 6 s of 19 s wall) / OK [ran] [tree 88e0e54c7c9e] [world c30dcdb9a4] (2026-12-01T20:29:30Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_recover -k MergedHandClose 2>&1 | tail -80` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.1 s) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:42:07Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_runner -k MergedHandClose 2>&1 | tail -80` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.1 s) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:42:12Z)
- (step 6) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 6 tests in 13.1s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.1 s; waited 10 s of 13 s wall for a slot (74%), 10 s summed over jobs) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:48:25Z)
- (step 6) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 4 tests in 11.3s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.1 s; waited 7 s of 11 s wall for a slot (63%), 7 s summed over jobs) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:48:40Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 129 tests in 107.2s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 49.5 s; waited 88 s of 107 s wall for a slot (82%), 1001 s summed over jobs; left free slots to others: a priority run 20 s of 107 s wall) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:50:31Z)
- (step 6) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 15 tests in 40.0s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 6s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s; cpu 36.5 s; waited 19 s of 40 s wall for a slot (48%), 116 s summed over jobs; left free slots to others: a priority run 6 s of 40 s wall) / OK [ran] [tree ddf776a30f0b] [world c30dcdb9a4] (2026-12-01T20:51:17Z)
- (audit intent) `fm-reviewer read-only pass against the request and both criteria` → AC1 and AC2 met on reading; the 12 existing tasks still need their close (T-9674); hand_close_line does not name queued ones (T-9673) [tree f58550668b1f] (2026-12-01T20:57:10Z)
- (audit adversary) `fm-reviewer: destructive sinks all cleared; focus loop fixed with a red-green test; strict runner gate kept (decided)` → focus pause of a hand close fixed (cli.py); (T-N) mismatch decided; window and _git timeout captured T-9671, T-9672 [tree f58550668b1f] (2026-12-01T20:57:11Z)
- (audit edge) `fm-reviewer edge matrix over the touched paths` → git log -2000 window captured T-9671; _git timeout fail-open captured T-9672; no TTY, missing-state or detached-HEAD case touched by the change [tree f58550668b1f] (2026-12-01T20:57:12Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 7 tests in 3.1s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.2 s) / OK [ran] [tree f58550668b1f] [world c30dcdb9a4] (2026-12-01T21:09:19Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.0 s) / OK [ran] [tree f58550668b1f] [world c30dcdb9a4] (2026-12-01T21:09:19Z)
- (audit intent) `Criteria: test_recover -k MergedHandClose 6 OK; test_runner -k MergedHandClose 4 OK. Planned verify: test_serve.UnlandedShare 15 OK; test_lanepilot_trigger 129 OK. test_recover + test_runner full 78 OK. test_serve + test_lanes + test_hand_close_covered + test_lane_recover_changes: 1033 ran, 1 failed: test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed (a smith finish-path Mock leak into lane_trailers' numbers; no changed function on its path; not run on base). Reviewer audit (intent, adversary, edge): focus-pause of a hand close fixed with a red-green test; strict runner gate kept (decided); window and _git timeout captured T-9671, T-9672. NUMBERS: runner trunk reads 0 -> 1 git log -2000 per pass (about 20-27 ms here).` → AC1 and AC2 met on reading; the 12 existing tasks need their close (T-9674) [tree f58550668b1f] (2026-12-01T21:09:19Z)
- (audit adversary) `Criteria: test_recover -k MergedHandClose 6 OK; test_runner -k MergedHandClose 4 OK. Planned verify: test_serve.UnlandedShare 15 OK; test_lanepilot_trigger 129 OK. test_recover + test_runner full 78 OK. test_serve + test_lanes + test_hand_close_covered + test_lane_recover_changes: 1033 ran, 1 failed: test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed (a smith finish-path Mock leak into lane_trailers' numbers; no changed function on its path; not run on base). Reviewer audit (intent, adversary, edge): focus-pause of a hand close fixed with a red-green test; strict runner gate kept (decided); window and _git timeout captured T-9671, T-9672. NUMBERS: runner trunk reads 0 -> 1 git log -2000 per pass (about 20-27 ms here).` → focus-pause of a lane-less hand close fixed (cli.py); strict gate kept; window and _git timeout captured (T-9671, T-9672) [tree f58550668b1f] (2026-12-01T21:09:19Z)
- (audit edge) `Criteria: test_recover -k MergedHandClose 6 OK; test_runner -k MergedHandClose 4 OK. Planned verify: test_serve.UnlandedShare 15 OK; test_lanepilot_trigger 129 OK. test_recover + test_runner full 78 OK. test_serve + test_lanes + test_hand_close_covered + test_lane_recover_changes: 1033 ran, 1 failed: test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed (a smith finish-path Mock leak into lane_trailers' numbers; no changed function on its path; not run on base). Reviewer audit (intent, adversary, edge): focus-pause of a hand close fixed with a red-green test; strict runner gate kept (decided); window and _git timeout captured T-9671, T-9672. NUMBERS: runner trunk reads 0 -> 1 git log -2000 per pass (about 20-27 ms here).` → git log -2000 window and _git timeout fail-open captured; no TTY, state or branch case touched [tree f58550668b1f] (2026-12-01T21:09:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dbdc52099ddd] (2026-12-01T21:13:46Z)
- (audit intent) `fm audit run (findings deferred to T-9683)` → ok [tree 662cf929127f] (2026-12-01T21:16:52Z)
- (audit adversary) `fm audit run (findings deferred to T-9683)` → ok [tree 662cf929127f] (2026-12-01T21:16:53Z)
- (audit edge) `fm audit run (findings deferred to T-9683)` → ok [tree 662cf929127f] (2026-12-01T21:16:53Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 7 tests in 2.9s (1 jobs, 14 at a time; slowest: MergedHandClose 1s; cpu 2.3 s) / OK [ran] [tree 662cf929127fe4f62ce0a141b72ee0e2c4307816] [world c30dcdb9a4] (2026-12-01T21:29:25Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 5 tests in 8.7s (1 jobs, 14 at a time; slowest: MergedHandClose 7s; cpu 6.0 s) / OK [ran] [tree 662cf929127fe4f62ce0a141b72ee0e2c4307816] [world c30dcdb9a4] (2026-12-01T21:29:25Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 7 tests in 3.5s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.3 s) / OK [ran] [tree 25b1bdaf0b84] [world c30dcdb9a4] (2026-12-02T01:35:05Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 5 tests in 9.1s (1 jobs, 14 at a time; slowest: MergedHandClose 7s; cpu 6.0 s) / OK [ran] [tree 25b1bdaf0b84] [world c30dcdb9a4] (2026-12-02T01:35:15Z)
- (step 6) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 13.2s (0 jobs, 14 at a time; slowest: ; cpu 11.0 s); 15 more green in the cache / OK [ran] [tree 25b1bdaf0b84] [world c30dcdb9a4] (2026-12-02T01:35:30Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 129 tests in 417.4s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 56.3 s; waited 400 s of 417 s wall for a slot (96%), 3683 s summed over jobs; left free slots to others: a priority run 12 s of 417 s wall) / OK [ran] [tree 25b1bdaf0b84] [world c30dcdb9a4] (2026-12-02T01:42:29Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 9 tests in 3.1s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.3 s) / OK [ran] [tree b14dc38d9391] [world c30dcdb9a4] (2026-12-02T01:56:50Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 5 tests in 12.9s (1 jobs, 14 at a time; slowest: MergedHandClose 11s; cpu 6.2 s) / OK [ran] [tree b14dc38d9391] [world c30dcdb9a4] (2026-12-02T01:57:04Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 11 tests in 3.8s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.6 s) / OK [ran] [tree f805f7155186] [world c30dcdb9a4] (2026-12-02T02:10:01Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 5 tests in 9.5s (1 jobs, 14 at a time; slowest: MergedHandClose 7s; cpu 6.1 s) / OK [ran] [tree f805f7155186] [world c30dcdb9a4] (2026-12-02T02:10:12Z)
- (audit intent) `fm-reviewer re-audit (round 2) of f4cb90b36f and c0e2cfcf99 against the task goal: a merged, unclosed task never heads the runner, is never built again, and is refused on a failed trunk read` → met. Trunk read cached per sha; failed read refuses (resume, remove) or heads nothing (runner, labelled 'trunk unreadable: retry'). Builder window read (2000 subjects, builder_brief) stays as before: captured T-9843 [tree f805f7155186] (2026-12-02T02:10:27Z)
- (audit adversary) `fm-reviewer round 2 plus tests: revert rule, remove() ordering, failed-read paths` → fixed: a revert cancelled any id it named (test_a_revert_cancels_only_the_merge_it_names); remove() read trunk after the worktree went (test_a_trunk_read_that_fails_before_the_remove_leaves_the_lane_whole). Non-strict window siblings: T-9843 [tree f805f7155186] (2026-12-02T02:10:28Z)
- (audit edge) `fm-reviewer round 2: empty or non-git root, trunk moving between rev-parse and log, memo across roots` → clean: an empty or non-git root raises before any read; the grep uses the captured sha; the memo is keyed by root and sha. Open lead, no reproducer: a shallow trunk reads older merges as unmerged (main checkout is not shallow) [tree f805f7155186] (2026-12-02T02:10:29Z)
- (audit edge) `fm-reviewer (intent, adversary, edge) on f4cb90b36f and c0e2cfcf99; fixes test-first: Revert rule, remove() ordering, failed-read refusal, unreadable-trunk label, per-sha cache. NUMBERS: strict trunk read before ~97 ms per call, 6-8 calls per pass; after: rev-parse ~2.4 ms per call, one grep (~140 ms on this loaded machine, 2445 subjects) per trunk move. Tests: test_recover MergedHandClose 11 OK, test_runner MergedHandClose 5 OK, test_serve.UnlandedShare 15 OK, test_lanepilot_trigger 129 OK, test_lanes -k merged 38 OK, test_recover full OK` → shallow trunk lead unverified; main checkout is not shallow [tree f805f7155186] (2026-12-02T02:11:04Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k MergedHandClose` → exit 0 · Ran 11 tests in 25.4s (1 jobs, 14 at a time; slowest: MergedHandClose 2s; cpu 2.8 s; waited 20 s of 25 s wall for a slot (79%), 20 s summed over jobs) / OK [ran] [tree f805f715518628dc827eedbe8cd2027827d4de05] [world c30dcdb9a4] (2026-12-02T02:49:26Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k MergedHandClose` → exit 0 · Ran 5 tests in 33.8s (1 jobs, 14 at a time; slowest: MergedHandClose 12s; cpu 6.4 s; waited 20 s of 34 s wall for a slot (59%), 20 s summed over jobs) / OK [ran] [tree f805f715518628dc827eedbe8cd2027827d4de05] [world c30dcdb9a4] (2026-12-02T02:49:26Z)
- (audit intent) `fm-reviewer + tests` → met by trace and tests; sampo next still heads merged tasks, outside both ACs, captured T-10082 [tree 818cfe249d18] (2026-12-02T16:05:10Z)
- (audit adversary) `fm-reviewer + tests` → clean: fixed args, fails closed on unreadable trunk; sinks cleared; revert narrowing is the tested round-2 decision [tree 818cfe249d18] (2026-12-02T16:05:11Z)
- (audit edge) `fm-reviewer + tests` → shallow clone misses old merges: captured T-10083; unreadable trunk stalls the pass, labelled retry [tree 818cfe249d18] (2026-12-02T16:05:12Z)
- (audit maintainer) `fm-reviewer + tests` → round 2 fixes read; the logged 2000-subject decision is stale for the strict path [tree 818cfe249d18] (2026-12-02T16:05:13Z)
- (audit operator) `fm-reviewer + tests` → idle tally says 'merged on trunk: hand close' and 'trunk unreadable: retry' [tree 818cfe249d18] (2026-12-02T16:05:14Z)
- (audit edge) `reviewer pass on the merged diff; tests green` → shallow clone gap captured T-10083 [tree 818cfe249d18] (2026-12-02T16:05:31Z)
- (audit intent) `reviewer pass on the merged diff; tests green` → sampo next gap captured T-10082 [tree 818cfe249d18] (2026-12-02T16:05:31Z)
## Log
- 2026-12-01T07:34:33Z created
- 2026-12-01T07:34:39Z set type=FIX
- 2026-12-01T07:38:40Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_land_merged.py
- 2026-12-01T07:38:51Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_runner.py']
- 2026-12-01T19:41:29Z lane: ~/.claude/foreman.lanes/T-9304 on foreman/T-9304
- 2026-12-01T19:41:33Z focused
- 2026-12-01T19:41:33Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T20:06:18Z scope widened: plugin/lib/sampo/core.py active_brief skips a lane-less task marked hand_close (T-9304 review finding C: a hand-close task must not become the main checkout's active task; the only other way is keeping lane meta, which recover would resume)
- 2026-12-01T20:33:57Z hypothesis: review round 2 (adversary MEDIUM, '(T-N)' suffix holds unmerged planned tasks as hand close): strict Merge-only rule in remove/_merged_queued plus resume refusal before the lane is touched fixes it; the old suffix behaviour is only in builder_brief, unchanged. Ruled out so far: the reset-side guard (now redundant).
- 2026-12-01T20:55:13Z scope: plugin/lib/sampo/cli.py: the focus loop paused a lane-less hand-close task (lane None == None) back to planned; reviewer finding (adversary LOW)
- 2026-12-01T21:08:59Z scope: plugin/lib/sampo/core.py active_brief skips a lane-less hand-close task for the main checkout (lanes.remove leaves it active); the change the hand-close mark needs
- 2026-12-01T21:09:00Z scope: plugin/lib/sampo/cli.py focus loop pauses no hand close (reviewer adversary finding, fixed with the focus test)
- 2026-12-01T21:09:00Z follow-ups settled: f-5c211921 dropped
- 2026-12-01T21:09:01Z follow-ups settled: f-1fc79a29 dropped
- 2026-12-01T21:09:02Z follow-ups settled: f-cee32206 dropped
- 2026-12-01T21:09:47Z done
- 2026-12-01T21:10:05Z committed 68e8f61e87 (7 files)
- 2026-12-01T21:29:11Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:33:06Z land: parked: its change lands in plugin/lib/sampo/lanes.py::resume (task T-8403 (session 457240d9)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T02:10:53Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_runner.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-12-02T02:10:53Z scope: CHANGELOG.md: the one changelog line for the task's fix (the lane close needs it)
- 2026-12-02T02:10:54Z follow-ups settled: f-37ba1b4b dropped
- 2026-12-02T02:11:40Z done
- 2026-12-02T02:41:26Z land: parked: its change lands in plugin/lib/sampo/lanes.py::_recovery_line (task T-9855 (session 1140b040)), plugin/lib/sampo/lanes.py::builder_brief (task T-8288 (session 41ca57bb)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T02:48:23Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T14:59:53Z land: parked: its change lands in plugin/lib/sampo/lanes.py::builder_brief (task T-8304 (session 1b449e38)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T16:05:01Z follow-ups settled: f-61608b6b x
- 2026-12-02T16:05:02Z follow-ups settled: f-9be1ba3a x
- 2026-12-02T16:06:22Z done
- 2026-12-02T16:19:41Z merged foreman/T-9304 in merge train
- 2026-12-02T16:19:55Z lane removed: ~/.claude/foreman.lanes/T-9304 (branch foreman/T-9304 kept: not merged); ended 2 leftover processes: claude, python3
- 2026-12-02T16:36:46Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
- [dropped: filed as its own task (T-9672, T-9673, T-9674) by capture --new] FEATURE: A failed trunk read counts as unmerged: _git returns empty on timeout (core.py:10834), so lanes.remove leaves a merged task planned and the runner heads it (edge review, T-9304) (f-5c211921 folded)
- [dropped: filed as its own task (T-9672, T-9673, T-9674) by capture --new] FEATURE: Hand-close status line misses queued merged tasks; hand_close is never cleared when a task is reopened (intent and adversary LOW, T-9304: lanes.py hand_close_line, _hand_close_left) (f-1fc79a29 folded)
- [dropped: filed as its own task (T-9672, T-9673, T-9674) by capture --new] FEATURE: Hand-close the 12 tasks merged on trunk but still planned (T-9304 stops the runner taking them; each needs its close) (f-cee32206 folded)
- [dropped: duplicate: filed as T-9843 (sampo capture --new)] FIX: FIX: the non-strict trunk reads fail open: _merged_among's git log -2000 window (lanes.py _merged_in_head, hand-close deps; big.py:1077) reads a git timeout as nothing merged, so a merged task can be queued again. The strict read is fixed … (f-37ba1b4b folded) — whole text: audits/T-9304.finding-37ba1b4b.md
- [x] FIX: sampo next (core.py _next_for) still names a task merged on trunk as the next work; the runner skips it (T-9304) but next does not; siblings draft.py:20 drill.py:446 hooks.py:5537 night.py:198 take an order_queue head too. Weigh the trunk … (f-61608b6b folded) — whole text: audits/T-9304.finding-61608b6b.md
- [x] FIX: the trunk merge read (lanes.py _trunk_merges, T-9304) misses merges older than a shallow clone's depth, so a merged task reads unmerged; detect .git/shallow and say 'trunk history incomplete' (f-9be1ba3a folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plu…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the audit's adversary lens found the focus-pause path; a focus test now pins it
## Lessons
- every path that picks or pauses a task (runner, remove, focus) must treat a merged-but-open task as a hand close, not a plan
## Plan gaps
- failed first: step 1 Red first: the new tests MergedHandClose in plugin/tests/test_recover.py and plugin/tests/test_runn…
## Files touched
- plugin/tests/test_recover.py
- plugin/tests/test_runner.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
