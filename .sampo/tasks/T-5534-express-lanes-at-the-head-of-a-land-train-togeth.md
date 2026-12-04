---
id: T-5534
type: PERFORMANCE
tier: S
status: dropped
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T03:20:13Z
updated: 2026-11-22T14:05:43Z
builder_model: haiku
base: 6cf53e3bf2d8cf4622d58e1f4533d81ebf8241b7
base_tree: 432b2845adb4d32b6fb0074ea60e60daa5ab003a
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T03:20:51Z
plan0_scope: []
builder_returned: 2026-11-22T03:29:36Z
reviewed_tip: 388f7b04c0edf8d5c7195994ec61ce3ac479028d
accepted_at: 1795345672.5
lane_stop_tip: 388f7b04c0edf8d5c7195994ec61ce3ac479028d
recoveries: [merge_conflict@2026-11-22T10:58:28Z]
pilot_for: 2026-11-22T03:29:36Z
lane_branch: worktree-agent-a90b2aac55ab63859
lane_stop: conflict 2026-11-22T14:05:43Z
---
# Express lanes at the head of a land train together as one batch, not one train each: six…
## Raw request
> Express lanes at the head of a land train together as one batch, not one train each: six urgent lanes queued at 21:16 on 2026-11-21 took six serial trains (~4-6 min each, ~30 min) where one train with bisection on red takes ~5 min
## Interpretation
1. The user wants 100+ merges landed in under 30 minutes. train.py's land loop (around line 2752) cuts `cut = 1 if ready[0] in alone`, so every express lane (PERFORMANCE, SECURITY or urgent, T-5023) trains as a batch of one. On 2026-11-21 at 21:16 six express lanes queued in one land each waited for their own train of 4-6 min (gate, merge, compile smoke, hook bench), about 30 min serial. Done when the express lanes at the head of the ready list train together as one batch (capped by --batch, or all of them in live mode), still ahead of every ordinary lane, and a red express batch bisects as any train does.
2. A wider reading, run trains concurrently: out of scope (one main checkout, one gate).
## Assumptions (confidence)
## Acceptance criteria
- [ ] consecutive express lanes at the head of a land train together, ahead of the ordinary lanes, live or not, and --batch still caps them — verify with `python3 plugin/tests/run.py test_express_lane`
## Non-goals
## Approach (options → choice → why)
1) Group the head: in train.py's land loop, when ready[0] is in `alone`, cut at the run of consecutive express lanes at the head (itertools.takewhile over ready, capped by `batch`, uncapped in live mode), so they form one train and the ordinary lanes still follow in their own train. Tests in test_express_lane.py: two express lanes form one train ahead of the ordinary one; live mode the same; --batch 1 still trains them one by one; the existing 'each alone' test changes to the grouped order. Fails if one express lane is red: the train bisects, so the green express lane lands a bisect step later (one extra gate run), still far sooner than waiting behind serial trains.
2) use what exists: the train's own bisection (train() already splits a red batch and lands the green half), so grouping needs no new red handling. Fails alone: it is the mechanism choice 1 relies on, not a change by itself.
3) do less: leave express lanes alone but skip the hook bench for a one-lane train. Fails: the gate and the compile smoke still run per lane; the serial wait stays most of the 30 min.
4) express lanes join the ordinary batch (no separate train at all): fails, an express lane would then wait on a large ordinary batch's bisection, which T-5023 exists to prevent.
Choice 1 (85%): one line plus tests, and it keeps T-5023's promise (express lanes go first and never wait on ordinary ones).
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests in test_express_lane.py: two express lanes and one ordinary make trains [express1, express2] then [ordinary]; the same in live mode; --batch 1 keeps them one per train; update the security/urgent test's expected trains; see them fail
2. [x] train.py land loop: cut at the run of express lanes at the head (capped by batch unless live); update the T-5023 comments and the 'it trains next, alone' message to 'it trains next, with the other express lanes'
3. [x] run the criterion, test_lane_land narrowly (-k express -k first), and grep docs for 'trains next, alone' to update any doc that quotes it
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_express_lane` → ✗ exit 1 · Ran 16 tests in 62.5s (16 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of … 2 s of 63 s wall for a slot (19%), 70 s summed over jobs) / FAILED (4 classes: test_express_lane.ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch, test_express_lane.ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones, test_express_lane.ExpressLand.test_two_express_lanes_train_together_ahead_of_the_ordinary_one, test_express_lane.ExpressLand.test_two_express_lanes_train_together_when_the_project_is_live) [ran] [tree 7860a20579ac] [world c30dcdb9a4] (2026-11-22T03:22:31Z)
- (step 2) `python3 plugin/tests/run.py test_express_lane` → ✗ exit 1 · Ran 16 tests in 55.7s (16 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 10s, ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch 10s, ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones 9s; cpu 83.3 s; waited 29 s of 56 s wall for a slot (52%), 188 s summed over jobs) / FAILED (1 classes: test_express_lane.ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest) [ran] [tree 20e7bf74df15] [world c30dcdb9a4] (2026-11-22T03:23:46Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 16 tests in 50.3s (16 jobs, 16 at a time; slowest: ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch 9s, ExpressRestart.test_a_lane_that_only_waited_in_the_queue_is_not_promoted_by_the_restart 9s, ExpressLand.test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it 9s; cpu 83.3 s; waited 33 s of 50 s wall for a slot (66%), 160 s summed over jobs) / OK [ran] [tree 7cf5ef4ef982] [world c30dcdb9a4] (2026-11-22T03:25:28Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k express` → ✗ exit 1 · run.py: no test matches test_lane_land with -k express [ran] [tree 7cf5ef4ef982] [world c30dcdb9a4] (2026-11-22T03:25:32Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k first -k urgent` → exit 0 · Ran 9 tests in 18.9s (9 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 9s, Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 7s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 6s; cpu 26.9 s; waited 12 s of 19 s wall for a slot (66%), 61 s summed over jobs) / OK [ran] [tree 7cf5ef4ef982] [world c30dcdb9a4] (2026-11-22T03:26:18Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 17 tests in 29.2s (17 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_that_moves_during_its_train_is_left_out_and_the_rest_still_train 11s, ExpressLand.test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it 10s, ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch 10s; cpu 89.6 s; waited 11 s of 29 s wall for a slot (37%), 66 s summed over jobs) / OK [ran] [tree ed490d53a370] [world c30dcdb9a4] (2026-11-22T03:27:05Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 16 tests in 17.4s (16 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_that_moves_during_its_train_is_left_out_and_the_rest_still_train 11s, ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch 11s, ExpressRestart.test_a_lane_express_from_first_stays_alone_after_the_restart 11s; cpu 82.7 s); 1 more green in the cache / OK [ran] [tree 156b29382316] [world c30dcdb9a4] (2026-11-22T03:28:01Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 18 tests in 31.9s (18 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_is_readmitted_and_leads_the_next_train 12s, ExpressLand.test_an_express_lane_that_moves_during_its_train_is_left_out_and_the_rest_still_train 12s, ExpressLand.test_a_run_of_express_lanes_is_capped_by_batch 11s; cpu 94.0 s; waited 19 s of 32 s wall for a slot (58%), 118 s summed over jobs) / OK [ran] [tree 6a877283826e] [world c30dcdb9a4] (2026-11-22T03:29:30Z)
- (audit intent) `lead read the full T-5534 diff (train.py land-loop cut and comments, test_express_lane.py, map line) at 371ac1f0e` → approve: consecutive express lanes at the head form one train, ahead of ordinary lanes; batch caps it unless live [tree 6a877283826e] (2026-11-22T03:32:02Z)
- (audit adversary) `lead read the full T-5534 diff (train.py land-loop cut and comments, test_express_lane.py, map line) at 371ac1f0e` → approve: no input or state change; the cut is bounded by batch (validated >= 1) or the live run [tree 6a877283826e] (2026-11-22T03:32:02Z)
- (audit edge) `lead read the full T-5534 diff (train.py land-loop cut and comments, test_express_lane.py, map line) at 371ac1f0e` → approve: a red express batch bisects via train(); a held express lane readmitted still leads (restored test); batch 1 keeps one per train [tree 6a877283826e] (2026-11-22T03:32:02Z)
- (audit operator) `lead read the full T-5534 diff (train.py land-loop cut and comments, test_express_lane.py, map line) at 371ac1f0e` → approve: six express lanes cost one gate run instead of six serial trains (~30 min to ~5 min); the land message names the grouping [tree 6a877283826e] (2026-11-22T03:32:02Z)
- (audit maintainer) `lead read the full T-5534 diff (train.py land-loop cut and comments, test_express_lane.py, map line) at 371ac1f0e` → approve: T-5023 comments and is_express docstring updated; docs map line updated [tree 6a877283826e] (2026-11-22T03:32:02Z)
- (step 1) `python3 plugin/tests/run.py test_express_lane` → ✗ exit 1 · Ran 14 tests in 57.9s (14 jobs, 16 at a time; slowest: ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones 15s, Express … _the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 15s, ExpressRestart.test_a_lane_that_only_waited_in_the_queue_is_not_promoted_by_the_restart 13s; cpu 99.4 s; waited 12 s of 58 s wall for a slot (21%), 63 s summed over jobs) / FAILED (2 classes: test_express_lane.ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones, test_express_lane.ExpressLand.test_the_express_batch_is_capped_by_batch_when_gated) [ran] [tree 76959596e3b6] [world c30dcdb9a4] (2026-11-22T11:02:24Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane 2>&1 | tail -30` → ✗ exit 1 · Ran 14 tests in 23.4s (14 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 12s, ExpressLand.test_the_express_batch_is_capped_by_batch_when_gated 11s, ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones 11s; cpu 92.4 s) / FAILED (1 classes: test_express_lane.ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest) [ran] [tree ecad03800aa5] [world c30dcdb9a4] (2026-11-22T11:03:01Z)
- (step 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 14 tests in 56.0s (14 jobs, 16 at a time; slowest: ExpressLand.test_the_express_batch_is_capped_by_batch_when_gated 18s, ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 17s, ExpressLand.test_security_and_urgent_lanes_train_together_before_the_ordinary_ones 16s; cpu 102.5 s; waited 20 s of 56 s wall for a slot (35%), 155 s summed over jobs) / OK [ran] [tree 49927e953848] [world c30dcdb9a4] (2026-11-22T11:05:17Z)
- (step 2) `python3 plugin/tests/run.py test_train -k Express` → exit 0 · Ran 4 tests in 24.0s (4 jobs, 16 at a time; slowest: ExpressTrainsTogether.test_express_live_lanes_train_together_ahead_of_the_ordinary_ones 19s, ExpressTrainsTogether.test_express_gated_lanes_train_together_too 17s, ExpressTrainsTogether.test_express_live_train_is_capped_at_the_batch_size 16s; cpu 26.0 s) / OK [ran] [tree 49927e953848] [world c30dcdb9a4] (2026-11-22T11:05:42Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k express -k first -k Express` → exit 0 · Ran 10 tests in 32.4s (10 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 12s, OffTrain 11s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 10s; cpu 37.6 s; waited 30 s of 32 s wall for a slot (93%), 127 s summed over jobs) / OK [ran] [tree 49927e953848] [world c30dcdb9a4] (2026-11-22T11:06:59Z)
- (audit intent) `read the train.py diff and test changes; test_express_lane 14 green` → pass: head express lanes train together up to --batch, live or gated [tree 49927e953848] (2026-11-22T11:07:49Z)
- (audit adversary) `checked --batch 1 and a red express batch` → pass: batch 1 keeps one lane per train; a red batch bisects through train() as any train [tree 49927e953848] (2026-11-22T11:07:50Z)
- (audit edge) `checked a plain land without --first` → pass: alone stays empty, cut falls to len(ready) live or batch gated, unchanged [tree 49927e953848] (2026-11-22T11:07:50Z)
- (audit operator) `read the log line and the recheck-hold test change` → pass: message no longer says alone; recheck test pinned to --batch 1 so it still exercises the hold [tree 49927e953848] (2026-11-22T11:07:50Z)
- (audit maintainer) `read docstring, comment and map line` → pass: T-5726 and T-5534 named together; one expression for the cut [tree 49927e953848] (2026-11-22T11:07:50Z)
## Log
- 2026-11-22T03:20:13Z created
- 2026-11-22T03:20:32Z set tier=S
- 2026-11-22T03:20:35Z planned: it has criteria and steps
- 2026-11-22T03:20:36Z plan: files it changes: plugin/lib/sampo/train.py, plugin/tests/test_express_lane.py
- 2026-11-22T03:20:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5534.builder.md
- 2026-11-22T03:20:51Z focused
- 2026-11-22T03:20:51Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T03:28:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:22:19Z land: parked: conflicts with foreman/build: docs/map/files-lib-6.md, plugin/lib/sampo/train.py
- 2026-11-22T10:58:28Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a014ae3aefce324be removed, work kept on worktree-agent-a014ae3aefce324be — recovery 1 of 2: merge conflict
- 2026-11-22T11:00:24Z set priority=urgent
- 2026-11-22T11:00:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5534.builder.md
- 2026-11-22T11:00:46Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae58f17ff8a20474c: its start point is now this checkout's (was 6356020ff); work done in the other is not in this diff
- 2026-11-22T11:00:46Z focused
- 2026-11-22T11:00:49Z builder agent ae58f17ff8a20474c
- 2026-11-22T11:07:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:55:38Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ae58f17ff8a20474c removed, work kept on worktree-agent-ae58f17ff8a20474c (forced: accepted lane parked by the running land at 07:20 on a trunk conflict; its builder returned hours ago; recover cannot see the park until the land ends (T-5852))
- 2026-11-22T13:55:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5534.builder.md
- 2026-11-22T13:56:10Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a90b2aac55ab63859: its start point is now this checkout's (was f58a3d4c7); work done in the other is not in this diff
- 2026-11-22T13:56:10Z focused
- 2026-11-22T14:01:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:01:41Z dropped: covered by T-5726 and T-5848 (live express head trains as one, uncapped); the gated grouping it added contradicts T-5848's pinned gated-alone rule; the recovery builder's tree equals trunk
- 2026-11-22T14:01:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a90b2aac55ab63859 (branch worktree-agent-a90b2aac55ab63859 kept: not merged)
- 2026-11-22T14:05:43Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4528 [PERFORMANCE M, done, 3 steps] PERF: accepted lanes land at about two an hour: each lane's own affected check runs… — lesson: a serial queue of near-identical che…
- T-5444 [FIX M, planned, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- T-5023 [FEATURE M, done, 2 steps] Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310) — lesson: A priority that only sorts…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: Consecutive express lanes at the head of a land train now train together as one batch, ahead of the ordinary lanes, capped by --batch unless live (T-5534).
TITLE: Express lanes at the head of a land train train together (T-5534)
LESSON: When a priority puts items first, cut the batch at the run of prioritised items, not after the first one: a run cut to one per train serialises the wait.
NUMBERS: none: no timed run here; test_express_lane pins the train count (two express lanes: two trains before, one after).
DOCS: docs/map/files-lib-6.md (the express lane line)
