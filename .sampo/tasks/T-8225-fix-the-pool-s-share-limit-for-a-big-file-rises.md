---
id: T-8225
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T21:03:01Z
updated: 2026-11-30T19:23:38Z
asked: derived
builder_model: local
builder_local: jarvis
base: 9e1583e2e19438060e29d86c1077f33087bc5dc6
base_tree: 3b991c0e3a8a2d4257ceafd80f44099b709a454d
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-29T21:09:48Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_returned: 2026-11-29T21:14:14Z
returned_tip: 737740567d2db2173e8c85cd052e9ac04b69425a
pilot_for: 2026-11-29T21:14:14Z
review_tree: a39fe8e73d06
reviewed_tip: 737740567d2db2173e8c85cd052e9ac04b69425a
ptier: small
ptier_why: claimed S
accepted_tip: 737740567d2db2173e8c85cd052e9ac04b69425a
accepted_at: 1795987019.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T21:14:14Z
pilot_done_tip: 004244caa4ada1f6994d15d4e7e827811092512a
pilot_done_at: 2026-11-29T21:17:00Z
lane_stop: merged 2026-11-29T22:14:06Z
verified: strong
---
# FIX: the pool's share limit for a big file rises from 4 to 16 lanes: 0 of 70 lane pairs on cli.py/lanes.py/core.py/train.py conflict, and the limit holds 293 of 421 planned tasks
## Raw request
> FIX: the pool's share limit for a big file rises from 4 to 16 lanes: 0 of 70 lane pairs on cli.py/lanes.py/core.py/train.py conflict, and the limit holds 293 of 421 planned tasks
## Interpretation
serve.SHARE_LANES = 4 (serve.py:491, T-8029) lets at most 4 unlanded lanes hold one big file (>= 256 KB) at once. With 22-23 unlanded lanes, cli.py (8 holders), hooks.py (8), lanes.py (7), train.py (6) and core.py (5) are saturated, so 293 of 421 planned lane-tier tasks wait and the runner leaves slots empty (run log: 4 slot(s) free, none filled). NUMBERS (2026-11-29, probes on live state): held tasks at SHARE_LANES 4/8/16/32 = 293/220/156/156; real git merge-tree conflicts among unlanded pairs sharing a big file: cli.py 0/28, lanes.py 0/21, core.py 0, train.py 0, hooks.py 1, test_lanes.py/test_hooks.py 0 (fmguard/test_guard conflicts are all T-3538/T-6681 guard rewrites).
Reading A (chosen): raise the shared limit to 16 so the big .py files stop gating the pool.
Reading B (ruled out): drop the share limit entirely. Ruled out: past ~16 the measured held count no longer falls (16 and 32 both hold 156), and an unbounded pile-up on one file raises land-time conflict odds for no gain.
## Assumptions (confidence)
## Acceptance criteria
- [x] Five to sixteen holders of one big file still let a sixteenth lane start, and the seventeenth waits; small files keep exclusive holds — verify with `python3 plugin/tests/run.py test_serve -k UnlandedShare`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the T-8029 share machinery (_Share, SHARE_BYTES, SHARE_LANES, _hits) already does per-file sharing; change only the constant. Fails if: more lanes on one file raise land-time conflicts (measured 1 in 70+ pairs on the big .py files). Likely outcome: 137 more tasks free at once.
2) Limit scaled by file size (bytes // 64 KB). Fails if: size is not what predicts conflicts; tests need per-size tables. Likely outcome: similar counts, more code.
3) Per-file limit learned from conflict history. Fails if: needs a conflict ledger that doesn't exist yet. Likely outcome: best fit, M-sized.
4) do less: SHARE_LANES = 8. Fails if: still holds 220 of 421. Likely outcome: a third of the gain.
5) Symbol-level exclusivity (T-7477). Fails if: L-sized. Likely outcome: the long-term answer; this is a step toward it.
Choice 1 (85%): one constant, measured gain, the curve flattens at 16.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: update test_serve UnlandedShare's limit assertions to 16 (the sixteenth holder fills it), run red
2. [x] Set SHARE_LANES to 16 in serve.py with a comment carrying the NUMBERS; run test_serve -k UnlandedShare and the whole test_serve
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 7 tests in 17.0s (1 jobs, 16 at a time; slowest: UnlandedShare 5s; cpu 9.7 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree 6e3071b2a70a] [world c30dcdb9a4] (2026-11-29T21:10:25Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 7 tests in 12.5s (1 jobs, 16 at a time; slowest: UnlandedShare 5s; cpu 5.4 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree c85e06579343] [world c30dcdb9a4] (2026-11-29T21:10:44Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 11.1s (1 jobs, 16 at a time; slowest: UnlandedShare 10s; cpu 8.5 s) / OK [ran] [tree a39fe8e73d06] [world c30dcdb9a4] (2026-11-29T21:11:00Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 11.1s (1 jobs, 16 at a time; slowest: UnlandedShare 10s; cpu 8.5 s) / OK [ran] [tree a39fe8e73d06] [world c30dcdb9a4] (2026-11-29T21:11:00Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 12.2s (7 jobs, 16 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 7s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 6s, UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file 2s; cpu 9.8 s; waited 10 s of 12 s wall for a slot (79%), 36 s summed over jobs) / OK [ran] [tree a39fe8e73d06657a2208549ea7a6bfcf4d90b997] [world c30dcdb9a4] (2026-11-29T21:14:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a39fe8e73d06] (2026-11-29T21:16:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a39fe8e73d06] (2026-11-29T21:16:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a39fe8e73d06] (2026-11-29T21:16:55Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 25.5s (7 jobs, 16 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file 2s; cpu 9.8 s; waited 20 s of 26 s wall for a slot (79%), 75 s summed over jobs) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:11:41Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 7 tests in 25.5s (7 jobs, 16 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file 2s; cpu 9.8 s; waited 20 s of 26 s wall for a slot (79%), 75 s summed over jobs) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:11:41Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:11:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 737740567d)` → as recorded before the merge, after lane tip 737740567d [tree b8765664ac54] (2026-11-30T04:11:41Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 737740567d)` → as recorded before the merge, after lane tip 737740567d [tree b8765664ac54] (2026-11-30T04:11:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 737740567d)` → as recorded before the merge, after lane tip 737740567d [tree b8765664ac54] (2026-11-30T04:11:41Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 737740567d)` → as recorded before the merge, after lane tip 737740567d [tree b8765664ac54] (2026-11-30T04:11:41Z)
## Log
- 2026-11-29T21:03:01Z created
- 2026-11-29T21:03:09Z set priority=urgent
- 2026-11-29T21:08:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8225.builder.md
- 2026-11-29T21:09:48Z focused
- 2026-11-29T21:09:48Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-29T21:10:00Z focused
- 2026-11-29T21:11:59Z follow-ups settled: f-6a0b67bc x
- 2026-11-29T22:14:06Z merged worktree-agent-a51efcd24c3017241 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:11:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:11:55Z done
- 2026-11-30T04:11:55Z land: close commit pending
- 2026-11-30T05:23:05Z committed ea8e463860 (1 file)
- 2026-11-30T05:23:06Z land: close committed
- 2026-11-30T19:23:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a51efcd24c3017241
## Follow-ups captured
- [x] PERFORMANCE: split the hub modules (cli.py 997 KB, lanes.py 762 KB, core.py 662 KB, hooks.py 605 KB) into packages by verb or subsystem, keeping the old import paths as shims, so lanes stop sharing files: these four files cause most pool holds and trai… (f-6a0b67bc folded) — whole text: audits/T-8225.finding-6a0b67bc.md
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-7467 [FIX M, done, 3 steps] Runner deadlock: lanes off the land path hold files, and a file-held head stalls the whole pool — lesson: a hold that waits on another acto…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- decision 2026-11-28: T-6745 review round 2: stop_causes is {} in a lane, so _unlanded still counts conflicted lanes (awaiting_merge includes them) and parked() covers th…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
