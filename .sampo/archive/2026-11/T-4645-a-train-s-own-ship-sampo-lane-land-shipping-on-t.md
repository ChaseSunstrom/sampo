---
id: T-4645
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T12:39:56Z
updated: 2026-11-14T18:11:33Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T13:31:27Z
plan0_scope: []
builder_returned: 2026-11-14T14:43:03Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
unproven: [docs, meaning]
lane_verified: e519b86c2ec42ca2e2ac62ee4ae0beca73215a69
---
# A train's own ship (sampo lane land: shipping on the grant) started while an earlier…
## Raw request
> A train's own ship (sampo lane land: shipping on the grant) started while an earlier sampo ship was still testing; it ran the full suite for 45 minutes and was then refused: 'origin main moved while testing; nothing was pushed' (2026-11-14, train g against ship b). A ship that starts while another ship of this project is in flight should wait for it and then test on the new main (or join it), never test a snapshot that the running ship is certain to make stale
## Interpretation
Reading 1 (chosen): on 2026-11-14 a merge train's own ship ('sampo lane land: shipping on the grant') started while an earlier 'sampo ship' of the same project was still testing its snapshot. It ran the whole suite (about 45 minutes) and was then refused: 'origin main moved while testing; nothing was pushed', because the first ship pushed meanwhile. The outcome was certain when it started. Wanted: a ship that starts while another ship of this project is alive (a live process, read from the ship's own lock or state, portable: no /proc-only check) does not test yet: it waits for the running one to end (with the existing wait deadline rules and one line saying what it waits on), then takes its snapshot from the new origin main and tests that; or, when the running ship's snapshot already contains every commit this one would ship, it ends at once saying so. The test grant is not spent by the wait. Reading 2 (ruled out): retry automatically after the refusal; that is a second full gate for nothing. Reading 3 (ruled out): forbid a train's ship while any ship runs; the commits would then wait for a human to ship again.
## Assumptions (confidence)
## Acceptance criteria
- [x] a ship started while another ship of the project is alive runs no tests until that one ends and then tests the moved main (or ends at once when its commits are already covered), a stale marker does not block, and the grant is kept through the wait — verify with `python3 plugin/tests/run.py test_ship_waits_for_ship`
## Non-goals
No change to what a ship tests or pushes; no force push; grants and their rules unchanged; no second queue.
## Approach (options → choice → why)
1) use what exists: ship's own in-flight marker and the 'an in-line ship goes on once the running ship is done' path that plugin/tests/test_land_ship.py Grant tests name (find why train g's ship did not take that path on 2026-11-14: reproduce with a fake running ship), train._ticks for liveness, the wait deadline helpers. Measure: tests in plugin/tests/test_ship_waits_for_ship.py: a ship started while another is alive runs no test command until the other ends, then snapshots the moved main; a running ship that already covers the commits ends this one with a line and no tests; a dead holder (stale marker) does not block; the grant survives the wait. Likely outcome: no gate run on a snapshot certain to go stale; fails if: the in-line path exists and was skipped for a reason the reproduction shows (then fix that reason, not a second mechanism). 2) join: the later ship hands its commits to the running one, which restarts its test on the larger set. Likely outcome: one gate for both; fails if: restarting wastes the first ship's progress when it was nearly done. 3) do less: only refuse the second ship at once with 'a ship is in flight: run it again after'. Likely outcome: no wasted gate; fails if: the train's commits stay unshipped until someone remembers. Choice 1 (80%).
## Risks and rollback
Risk: a hung first ship holds the second for ever; the stale-wait deadline applies and a dead holder never blocks. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py; past FIXes T-4455.
## Execution prompt
## Steps
1. [x] reproduce the wasted gate with a fake running ship and say why the existing in-line path was not taken; failing tests in plugin/tests/test_ship_waits_for_ship.py; the wait; test_land_ship green; map note in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T13:53:33Z step 1/1: reproduce the wasted gate with a fake running ship and say why the existing in-line path was not taken; failing tests in plugin/tests/test_ship_waits_for_ship.py; the wait; test_land_ship green; map note in docs/map/files-lib-4.md
- git: worktree-agent-a3db9cc60fb0e4b6c; 1 uncommitted: plugin/tests/test_ship_waits_for_ship.py
- touched since last checkpoint: plugin/tests/test_ship_waits_for_ship.py, .fm-scratch/ship_claim_draft.py
## Docs impact
docs/map/files-lib-4.md (the `fm ship` beside another ship note).
## Verification evidence
- `python3 plugin/tests/run.py test_ship_waits_for_ship` → ✗ exit 1 · Ran 9 tests in 570.4s (9 jobs, 8 at a time; slowest: ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main 481s, Shi … han_a_ship_may_run_never_blocks, test_ship_waits_for_ship.ShipWaits.test_a_holder_that_is_gone_never_blocks, test_ship_waits_for_ship.ShipWaits.test_a_live_pid_that_began_at_another_time_is_a_reused_pid_and_never_blocks, test_ship_waits_for_ship.ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main, test_ship_waits_for_ship.ShipWaits.test_a_ship_is_claimed_while_it_runs_and_a_red_one_clears_its_claim, +3 more) (start tree + this task's tests) [ran] [tree 5ce8a4755e42] [world c30dcdb9a4] (2026-11-14T14:13:37Z)
- `python3 plugin/tests/run.py test_ship_waits_for_ship` → ✗ exit 1 · Ran 9 tests in 570.6s (9 jobs, 8 at a time; slowest: ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main 375s, Shi … eside_a_running_one_waits_runs_no_test_then_tests_the_moved_main, test_ship_waits_for_ship.ShipWaits.test_the_wait_is_bounded_and_the_grant_survives_it, test_ship_waits_for_ship.ShipWaits.test_a_claim_older_than_a_ship_may_run_never_blocks, test_ship_waits_for_ship.ShipWaits.test_a_ship_whose_commits_the_running_ship_already_carries_ends_at_once_without_tests, test_ship_waits_for_ship.ShipWaits.test_a_holder_that_is_gone_never_blocks, +2 more) [ran] [tree 5ce8a4755e42] [world c30dcdb9a4] (2026-11-14T14:13:37Z)
- (step 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · Ran 9 tests in 16.8s (9 jobs, 8 at a time; slowest: ShipWaits.test_two_real_ships_the_second_waits_for_the_first_then_tests_the_moved_main 5s, ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main 4s, ShipWaits.test_the_wait_is_bounded_and_the_grant_survives_it 3s; cpu 8.8 s; waited 7 s of 17 s wall for a slot (43%), 33 s summed over jobs) / OK [ran] [tree 775080528872] [world c30dcdb9a4] (2026-11-14T14:22:38Z)
- `python3 plugin/tests/run.py test_ship_waits_for_ship` → ✗ exit 1 · Ran 9 tests in 571.2s (9 jobs, 8 at a time; slowest: ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main 421s, Shi … ests_the_moved_main, test_ship_waits_for_ship.ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main, test_ship_waits_for_ship.ShipWaits.test_the_wait_is_bounded_and_the_grant_survives_it, test_ship_waits_for_ship.ShipWaits.test_a_ship_is_claimed_while_it_runs_and_a_red_one_clears_its_claim, test_ship_waits_for_ship.ShipWaits.test_a_ship_whose_commits_the_running_ship_already_carries_ends_at_once_without_tests) (start tree + this task's tests) [ran] [tree 775080528872] [world c30dcdb9a4] (2026-11-14T14:52:45Z)
- `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 9 more green in the cache / OK [ran] [tree 775080528872] [world c30dcdb9a4] (2026-11-14T14:52:45Z)
- (audit self) `lane diff read from the main checkout: release.py keeps a ship_claim in the project meta under the project lock (pid, start ticks, head, picks); a second ship waits for a live claim with no test run, ends at once when its commits are covered, and plans again from the moved main after the wait; the claim is cleared only by the process that took it` → pass: proved red to green (test_ship_waits_for_ship, 9 tests) [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (audit intent) `asked: no gate on a snapshot certain to go stale, a stale holder never blocks, the grant is kept through the wait; cause named (the train's liveness read a marker only its own detached ship writes)` → pass [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (audit edge) `a reused pid is told apart by its start ticks; a claim older than the ship cap plus five minutes is dead; where ticks cannot be read the pid alone answers; the wait is bounded by the ship cap and then refuses without pushing; a covered ship that is later refused must be run again (said in its line)` → pass with that last limit recorded [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 9 more green in the cache / OK [ran] [tree 4be135d42d08] [world c30dcdb9a4] (2026-11-14T17:39:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f7ef9033d)` → as recorded before the merge, after lane tip f7ef9033d [tree 4be135d42d08] (2026-11-14T17:39:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f7ef9033d)` → as recorded before the merge, after lane tip f7ef9033d [tree 4be135d42d08] (2026-11-14T17:39:35Z)
## Log
- 2026-11-14T12:39:56Z created
- 2026-11-14T13:30:52Z planned: it has criteria and steps
- 2026-11-14T13:31:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4645.builder.md
- 2026-11-14T13:31:27Z focused
- 2026-11-14T13:31:27Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T14:43:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T15:18:36Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×19, debug-test ×7; reword the description or retire it
    WARN  state size           foreman-4a056f 6470 MB (most in exam: 5482 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             115 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1517 (verb:evolve, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in config-c6930b, foreman-desktop-d33873, foreman-improve-20260927-4cffe6, gitter-588bc6, jarvis-fa4d9b, 4 left out: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 178k over 8413 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 58 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          727 unreleased CHANGELOG entries, 12 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  disk                 5 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: lane build output (1 target folder, shared) 8.7 GB, lane build output (10 target folders) 3.8 GB, no-task lane merge70 428.0 MB, done lane T-0663 15.4 MB, done lane T-0662 15.4 MB, 17 left out (sampo tidy --apply removes the lanes); builder worktrees: foreman 41, volt 18, kith 4 (git worktree list; fm lane rm the merged ones)
    
    fm doctor: FAILED (64 pass, 15 warn, 1 fail)
- 2026-11-14T17:33:48Z merged worktree-agent-a3db9cc60fb0e4b6c in merge train
- 2026-11-14T17:40:07Z done
- 2026-11-14T17:40:16Z committed ddfa6ad77 (1 file)
- 2026-11-14T17:40:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3db9cc60fb0e4b6c
- 2026-11-14T18:11:33Z verified: the full suite is green on 35dda7d2e, which contains e519b86c2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-4540 [FIX M, done, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile… — lesson: A lock that guards one writer is not a guard i…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- decision 2026-10-30: [revisited: feel free to push to main] [cites: user steer 2026-10-29: push to main without asking] [check: python3 plugin/tests/run.py test_ship.Shi…
## Close fields
CHANGELOG: `fm ship` started while another ship of the project is running now says what it waits on, runs no test until that ship ends, then tests the moved origin main, or ends at once when the running ship already carries its commits (T-4645).
TITLE: A ship beside a running ship waits without testing (T-4645)
LESSON: A wait that reads one writer's marker misses every other writer of the same resource, so put the claim where all the writers pass.
NUMBERS: wasted gate: about 45 min of suite beside a running ship → 0 test runs until it ends (new test shows 0 runs while waiting; 9 tests in 16.8 s).
DOCS: docs/map/files-lib-4.md (the `fm ship` beside another ship note).
WHY-NOT-CAUGHT: none: the in-line ship's wait test used a hand-written train marker, so no test ran a hand ship beside it.
## Measurements
wasted gate: about 45 min of suite beside a running ship → 0 test runs until it ends (new test shows 0 runs while waiting; 9 tests in 16.8 s).
## Why not caught
none: the in-line ship's wait test used a hand-written train marker, so no test ran a hand ship beside it.
## Lessons
- A wait that reads one writer's marker misses every other writer of the same resource, so put the claim where all the writers pass.
## Files touched
- plugin/tests/test_ship_waits_for_ship.py
- .fm-scratch/ship_claim_draft.py
- plugin/lib/sampo/release.py
- docs/map/files-lib-4.md
