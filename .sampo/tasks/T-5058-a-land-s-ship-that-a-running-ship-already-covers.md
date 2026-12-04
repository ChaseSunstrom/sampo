---
id: T-5058
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T03:56:38Z
updated: 2026-11-22T05:33:02Z
base: 8fded3d67451ca865e5a15ec01160ec99efdbd4d
accepted_at: 1795061527.8
base_tree: 23493431466c05763f8a8d7b2bb99e98f0f68216
lane_stop: merged 2026-11-19T21:57:38Z
lane_verified: 6a7cebe5872a537b376e88db82978acf536dbb57
verified: strong
---
# A land's ship that a running ship already covers never spends the publish grant
## Raw request
> A land's ship that a running ship already covers never spends the publish grant
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a land's final ship (in line or detached) whose sampo ship printed 'nothing to ship here: the running ship … already carries every commit' leaves the grant held; a true nothing-to-push still spends it — verify with `python3 plugin/tests/run.py test_land_ship`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_land_ship for _ship and _settle with a covered ship's output
2. [x] release.COVERED marks that line; train._ship and train._settle skip the spend on it
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_ship` → exit 0 · Ran 0 tests in 24.1s (0 jobs, 8 at a time; slowest: ; cpu 3.8 s); 26 more green in the cache / OK [ran] [tree a71c8fad92a6] [world c30dcdb9a4] (2026-11-19T04:05:42Z)
- (step 2) `python3 plugin/tests/run.py test_land_ship test_train test_lane_train` → exit 0 · Ran 18 tests in 76.4s (11 jobs, 8 at a time; slowest: WorktreeGone 2s, Flaky_.test_a_different_flaky_class_each_round_drops_no_lane_and_never_reaches_the_cap 2s, Flaky_.test_a_lane_that_really_breaks_a_class_is_still_dropped_beside_a_flaky_one 2s; cpu 16.8 s; waited 70 s of 76 s wall for a slot (91%), 327 s summed over jobs; left free slots to others: a priority run 2 s of 76 s wall); 240 more green in the cache / OK [ran] [tree a71c8fad92a6] [world c30dcdb9a4] (2026-11-19T04:06:59Z)
- (audit edge) `a covered ship then refused, and a covered ship whose runner died` → the running ship keeps the grant either way: a refused or dead one leaves it held for the next ship, as T-4645 says (run fm ship again) [tree a71c8fad92a6] (2026-11-19T04:07:08Z)
- (audit intent) `both spend sites (_ship in line, _settle detached) read the same COVERED line` → a true nothing-to-push still spends; 258 land/train tests OK [tree a71c8fad92a6] (2026-11-19T04:07:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 1 tests in 9.5s (1 jobs, 8 at a time; slowest: EnvClassified 0s; cpu 7.7 s); 24 more green in the cache / OK [ran] [tree a71c8fad92a6] [world c30dcdb9a4] (2026-11-19T04:12:07Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_land_ship on tree e7530345df3a [ran] [tree e7530345df3a] [world c30dcdb9a4] (2026-11-19T21:57:41Z)
- `python3 plugin/tests/run.py test_land_ship` → ✗ exit 1 · Ran 26 tests in 30.1s (19 jobs, 16 at a time; slowest: Cap 2s, HoldHook 1s, Grant.test_grant_an_in_line_ship_never_runs_beside_a_detached_one 0s; cpu … ands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship, test_land_ship.Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trains_minutes, test_land_ship.Behind.test_behind_a_refused_ship_is_a_line_and_an_event_never_a_stopped_land, test_land_ship.Times.test_times_status_shows_the_last_lands_accept_to_live_median, test_land_ship.Times.test_times_the_ledger_has_each_trains_and_each_ships_duration, +12 more) (start tree + this task's tests) [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:20:25Z)
- `python3 plugin/tests/run.py test_land_ship` → exit 0 · Ran 26 tests in 42.6s (6 jobs, 16 at a time; slowest: Sha 29s, Times 23s, Behind 19s; cpu 43.5 s; waited 17 s of 43 s wall for a slot (39%), 58 s summed over jobs) / OK [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:20:25Z)
- `python3 plugin/tests/run.py test_land_ship` → ✗ exit 1 · Ran 26 tests in 26.1s (25 jobs, 16 at a time; slowest: Cap 2s, HoldHook 1s, Grant.test_grant_a_refused_ship_gives_nothing_back 0s; cpu 16.5 s) / FAILE … ds_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship, test_land_ship.Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land, test_land_ship.Times.test_times_status_shows_the_last_lands_accept_to_live_median, test_land_ship.Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trains_minutes, test_land_ship.Behind.test_behind_a_refused_ship_is_a_line_and_an_event_never_a_stopped_land, +18 more) (start tree + this task's tests) [ran] [tree 3fce20833cc1] [world c30dcdb9a4] (2026-11-22T04:11:32Z)
- `python3 plugin/tests/run.py test_land_ship` → exit 0 · Ran 26 tests in 59.4s (6 jobs, 16 at a time; slowest: Sha 35s, Times 26s, Behind 24s; cpu 48.1 s; waited 20 s of 59 s wall for a slot (34%), 32 s summed over jobs) / OK [ran] [tree 3fce20833cc1] [world c30dcdb9a4] (2026-11-22T04:11:32Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 36264b9001e8] [world c30dcdb9a4] (2026-11-22T05:32:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a1948519)` → as recorded before the merge, after lane tip 0a1948519 [tree 36264b9001e8] (2026-11-22T05:32:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a1948519)` → as recorded before the merge, after lane tip 0a1948519 [tree 36264b9001e8] (2026-11-22T05:32:34Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a1948519)` → as recorded before the merge, after lane tip 0a1948519 [tree 36264b9001e8] (2026-11-22T05:32:34Z)
## Log
- 2026-11-19T03:56:38Z created
- 2026-11-19T03:56:47Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_land_ship`
- 2026-11-19T03:56:47Z seen twice on 2026-11-19 (03:36Z, 03:45Z): land.log 'Ship (T-4993's grant): nothing to ship here: the running ship (pid 1714939 …) already carries every commit', then grant_spent by sampo lane land; the hand ship's push 3 min later: 'the publish grant was already spent; nothing was pushed'. Cause: release._ship_gate returns covered with exit 0, and train._ship (keep=False) / train._settle (final) read exit 0 with the grant still held as nothing left to push.
- 2026-11-19T03:56:50Z lane: ~/.claude/foreman.lanes/T-5058 on foreman/T-5058
- 2026-11-19T04:05:42Z start point recorded late (no focus had kept one): its diff starts at fdf50b3
- 2026-11-19T04:07:08Z check started on 0a1948519 (pid 2547882, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5058.log)
- 2026-11-19T04:11:52Z repo-shape modules green on 0a1948519: the check runs the rest without the classes
- 2026-11-19T04:12:07Z check green on 0a1948519
- 2026-11-19T21:57:38Z merged foreman/T-5058 in merge train
- 2026-11-19T21:57:54Z land: close refused: T-5058 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5058 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5058 --run "<test cmd>", both times), or say why there is none (sampo task set T-5058 --section "Regression test" --text "none: <why>"); its lane … @ 7ed68aa507dc 0a1948519 4b96c957ba4d
- 2026-11-20T03:08:11Z verified: the full suite is green on a5f7e2086, which contains 6a7cebe58
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:34Z land: close refused: T-5058 not finished, nothing ran: 2 things missing; T-5058: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; no red→green proof: sampo task prove T-5058 --run "<test cmd>" (runs it on the start tree with this task's te… @ 7ed68aa507dc 0a1948519 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:11:57Z land: close refused: T-5058 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5058 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5058 --run "<test cmd>", both times), or say why there is none (sampo task set T-5058 --section "Regression test" --text "none: <why>"); its lane … @ 7ed68aa507dc 0a1948519 c17377dad809
- 2026-11-22T02:47:31Z land: close refused: T-5058 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5058 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5058 --run "<test cmd>", both times), or say why there is none (sampo task set T-5058 --section "Regression test" --text "none: <why>"); its lane … @ 7ed68aa507dc 0a1948519 022bffa543a5
- 2026-11-22T05:32:44Z done
- 2026-11-22T05:32:55Z committed 8318f8869 (1 file)
- 2026-11-22T05:33:02Z lane removed: ~/.claude/foreman.lanes/T-5058
## Follow-ups captured
## Close fields
CHANGELOG: A land whose last ship finds a running ship already carrying every commit no longer spends the publish grant: the running ship pushes them and spends it, instead of being refused at its push after its tests (T-5058).
TITLE: A covered land ship leaves the publish grant for the ship that covers it (T-5058)
LESSON: A zero exit that means "someone else is doing it" is not "nothing left to do": spend a one-time grant only on the outcome that consumed it.
NUMBERS: twice on 2026-11-19 (03:36Z, 03:45Z) a hand ship of 17 commits was refused at its push after 3 and 2 min of tests.
DOCS: none
## Measurements
twice on 2026-11-19 (03:36Z, 03:45Z) a hand ship of 17 commits was refused at its push after 3 and 2 min of tests.
## Lessons
- A zero exit that means "someone else is doing it" is not "nothing left to do": spend a one-time grant only on the outcome that consumed it.
