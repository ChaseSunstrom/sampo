---
id: T-4756
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-15T21:30:54Z
updated: 2026-11-16T08:37:59Z
builder_model: haiku
base: 3336f04b1a024af554f102f634f4c35985fce65c
base_tree: e7a77681d3d42c884a9dca90c938a2cf77848ec9
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-16T05:26:38Z
plan0_scope: []
builder_returned: 2026-11-16T05:59:46Z
lane_stop: merged 2026-11-16T07:43:01Z
lane_verified: affe945416040a5fbb77fffc3a629b183163fb80
verified: strong
unproven: [docs, meaning]
---
# Sampo lane merge with one id does a plain merge with no gate (2026-11-15: T-4742 merged…
## Raw request
> sampo lane merge with one id does a plain merge with no gate (2026-11-15: T-4742 merged into the trunk ungated because my train helper passed a single id; with several ids the same verb runs a gated train). Wanted: one id gets the same gate as a train of one, or the verb says loudly that no gate ran and what runs it
## Interpretation
sampo lane merge with several ids runs a merge train: the lanes are merged in a scratch worktree, the affected tests run once as the gate, a red is bisected, and only green work reaches the trunk. With one id the same verb does a plain merge into the trunk and no gate runs. On 2026-11-15 a helper script passed a single id and T-4742 (a guard and risk-budget change) reached the trunk with no gate run; nothing said so. Wanted (reading 1): one id gets the same gate as a train of one, so the verb's safety does not depend on how many ids it was given; the output names the gate that ran. Where a gate result for exactly this merge already exists (the lane's own recorded affected run on a tree that already holds the trunk's head) it may be reused as the train reuses results, and the line says so. Reading 2 (ruled out): keep the plain merge and print a loud line that no gate ran; a line in a script's captured output is read by nobody, which is how it happened. Reading 3 (ruled out): refuse one id; lane land and the close path call the same merge for a single lane and would break.
## Assumptions (confidence)
## Acceptance criteria
- [x] a single lane whose change turns an affected test red does not reach the trunk through lane merge with one id, and the output names the red test; a green one lands with the gate named in the output — verify with `python3 plugin/tests/run.py test_lane_train`
- [x] every caller of the single-lane merge is listed with the path it takes, and the callers' modules are green — verify with `python3 plugin/tests/run.py test_lane_train test_land_ship test_lanes`
## Non-goals
No change to what the gate runs or to bisecting. No change to sampo lane land's own checks beyond taking the gated path. No new flag to skip the gate.
## Approach (options → choice → why)
Option A: use what exists: train.train(p, main, ids) and its gate, bisect and deferred verify; the single-id path in the lane merge verb (find it from cmd for 'lane merge' in cli.py and lanes.merge); the tests test_lane_train and test_land_ship. Failing test first: a lane whose change breaks a test in a module it affects, merged with one id, must not reach the trunk and must name the red test; today it merges. Then route one id through the train of one (same lock, same scratch worktree, same result line), keeping every caller that needs the old plain merge working by an explicit internal parameter they pass (the train itself when it lands its gated result; lane land --merged), never by a count of ids. A flag --no-gate is not added. Likely outcome: 30 to 80 lines and a test class. fails if: a caller relied on the one-id merge being instant (close-time landings inside sampo task finish would then run a gate inside a close: find each caller, list it in the report with which path it now takes and why). Option B: print a loud ungated warning. Likely outcome: 5 lines. fails if: scripts capture output, as on 2026-11-15. Option C: do less: fix only my helper to refuse fewer than two ids. fails if: any other session or person types one id. Choice A (80%).
## Risks and rollback
Risk: single-lane merges take minutes instead of seconds; the gate's affected-only run and result reuse bound it; report the measured time for a one-lane train on a small lane. Risk: a close path that merges one lane now blocks on a gate; listed per caller. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing one-id test; one id through the train of one; callers pass an explicit parameter; callers' modules green; map note
## Resume here
<!-- auto -->
- 2026-11-16T05:48:24Z steps 1/1 done
- git: worktree-agent-a68b1106ec5ac11b4; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/tests/test_lanes.py, docs/map/files-lib-5.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train test_land_ship test_lanes` → exit 0 · Ran 142 tests in 26.9s (107 jobs, 8 at a time; slowest: Sha 17s, SelfChangeGate 6s, Land 4s; cpu 82.7 s; waited 12 s of 27 s wall for a slot (45%), 12 s summed over jobs); 193 more green in the cache / OK [ran] [tree ff39e3be211f] [world c30dcdb9a4] (2026-11-16T05:34:16Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_land_ship test_lanes test_land_merged` → exit 0 · Ran 143 tests in 28.6s (118 jobs, 8 at a time; slowest: Sha 16s, SelfChangeGate 6s, Land 3s; cpu 92.6 s; waited 14 s of 29 s wall for a slot (49%), 19 s summed over jobs); 208 more green in the cache / OK [ran] [tree 50b079a20cec] [world c30dcdb9a4] (2026-11-16T05:55:07Z)
- `python3 plugin/tests/run.py test_lane_train test_lanes` → ✗ exit 1 · Ran 314 tests in 31.5s (180 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 6s, SelfChangeGate 6s; cpu 141.6 s; waited 23 s of 32 s wall for a slot (74%), 25 s summed over jobs) / FAILED (2 classes: test_lane_train.OneId, test_lanes.MergeTrain.test_a_merge_of_one_id_is_still_the_single_lane_merge) (start tree + this task's tests) [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:52:58Z)
- `python3 plugin/tests/run.py test_lane_train test_lanes` → exit 0 · Ran 211 tests in 26.4s (108 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, PostMergeVerify 4s; cpu 84.9 s; waited 14 s of 26 s wall for a slot (53%), 15 s summed over jobs); 138 more green in the cache / OK [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:52:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 55 more green in the cache / OK [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:53:16Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_land_ship test_lanes` → exit 0 · Ran 82 tests in 12.1s (79 jobs, 8 at a time; slowest: Times.test_times_the_ledger_has_each_trains_and_each_ships_duration 3s, Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trains_minutes 3s, Times.test_times_status_shows_the_last_lands_accept_to_live_median 3s; cpu 44.6 s; waited 7 s of 12 s wall for a slot (62%), 15 s summed over jobs); 291 more green in the cache / OK [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:53:16Z)
- (audit intent) `self: one reviewer pass and a re-check saved as T-4756-review (a lane commit between the judgment and the train would have skipped the guard, the self-change gate, the private-term check and the criteria: the judged tip is now pinned and a moved lane is refused), re-read and approved; train 1116a's gate passed with it merged` → sampo lane merge with one id is a train of one: a lane that turns an affected test red is refused, the output names the gate and the red test [tree f6a83e08ce27] (2026-11-16T07:53:16Z)
- (audit adversary) `self: one reviewer pass and a re-check saved as T-4756-review (a lane commit between the judgment and the train would have skipped the guard, the self-change gate, the private-term check and the criteria: the judged tip is now pinned and a moved lane is refused), re-read and approved; train 1116a's gate passed with it merged` → the merge trusts only the lane tip it judged; a lane that moves mid-merge is refused with 'run it again' and nothing lands; a retry is not counted as a refusal [tree f6a83e08ce27] (2026-11-16T07:53:16Z)
- (audit edge) `self: one reviewer pass and a re-check saved as T-4756-review (a lane commit between the judgment and the train would have skipped the guard, the self-change gate, the private-term check and the criteria: the judged tip is now pinned and a moved lane is refused), re-read and approved; train 1116a's gate passed with it merged` → a project with no checks falls back to the plain merge and says no gate ran; a builder can still remove the project's gate with sampo check rm (captured as T-4785) [tree f6a83e08ce27] (2026-11-16T07:53:16Z)
- (audit self) `self: one reviewer pass and a re-check saved as T-4756-review (a lane commit between the judgment and the train would have skipped the guard, the self-change gate, the private-term check and the criteria: the judged tip is now pinned and a moved lane is refused), re-read and approved; train 1116a's gate passed with it merged` → no findings [tree f6a83e08ce27] (2026-11-16T07:53:16Z)
## Log
- 2026-11-15T21:30:54Z created
- 2026-11-16T02:45:06Z planned: it has criteria and steps
- 2026-11-16T05:26:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4756.builder.md
- 2026-11-16T05:26:38Z focused
- 2026-11-16T05:26:38Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-16T05:34:30Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T05:55:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T07:43:01Z merged worktree-agent-a68b1106ec5ac11b4 in merge train
- 2026-11-16T07:53:35Z verified: the full suite is green on 4eeb2ca6b, which contains affe94541
- 2026-11-16T07:56:33Z done
- 2026-11-16T08:37:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a68b1106ec5ac11b4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4705 [PERFORMANCE M, done, 1 steps] PERF: a hand close of a lane the train already merged and gated re-runs its affected tests (T-4684: 1630 s of a 1685 s close), whil…
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: `sampo lane merge` with one id is now a train of one, with the same gate as a multi-id train and the gate named in its output, so a red lane can no longer reach the trunk through a helper that passes one id (T-4756).
TITLE: One-id lane merge goes through the merge gate (T-4756)
LESSON: Two entry points for one action must share one gate: branching on argument count left the cheap path ungated, so route both through the same code and test the single-id form of every gated verb.
NUMBERS: one gated single-id merge: about 1.6 s end to end in a tiny fixture repo (test run time, includes setup); no before figure, since the plain merge ran no gate.
DOCS: `docs/map/files-lib-5.md` (one-id merge through the train of one)
## Measurements
one gated single-id merge: no gate before, about 1.6 s with the gate on a small fixture repository
## Why not caught
the single merge and the train were tested apart; no test asked that both paths run the same checks
## Lessons
- when a verb has a single-item shortcut around a gate, route the single item through the gate itself, and pin what was judged so skipped re-checks cannot trust a moved target
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- docs/map/files-lib-5.md
