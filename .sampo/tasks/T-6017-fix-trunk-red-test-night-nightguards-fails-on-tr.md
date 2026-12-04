---
id: T-6017
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_night.py, plugin/lib/sampo/night.py]
depends_on: []
source: discovered
created: 2026-11-22T22:41:02Z
updated: 2026-11-26T00:16:20Z
asked: derived
builder_model: sonnet
base: 1bacee32728bd589b09d2ee272e685f8c7eb4473
base_tree: 6dcdb13f75090552bea1dbb5b9bc6b1b112f87dd
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-22T22:42:15Z
plan0_scope: [plugin/tests/test_night.py, plugin/lib/sampo/night.py]
builder_returned: 2026-11-22T22:47:33Z
pilot_for: 2026-11-22T22:47:33Z
review_tree: 66db882de4c2
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795387687.3
pilot_tip: 7cac1086dde82035211009a5800ced758d0306c7
pilot_done_for: 2026-11-22T22:47:33Z
lane_stop: merged 2026-11-22T22:58:07Z
reviewed_tip: 7cac1086dde82035211009a5800ced758d0306c7
verified: strong
---
# FIX: trunk red: test_night.NightGuards fails on trunk today (Sunday 2026-11-22; the…
## Raw request
> FIX: trunk red: test_night.NightGuards fails on trunk today (Sunday 2026-11-22; the weekly landscape job looks date-dependent): make the test pin its clock so it passes every weekday
## Interpretation
test_night.NightGuards is red on trunk (3 of 6: two 'ran [second session, landscape] != [second session]' and test_night_breaker_stops_after_two_failed_jobs FileNotFoundError on the stub's seen file). The stub claude on PATH is no longer run by the night's 'second session' job (no seen file; its 0.5 cost never counts), so the spend and usage stops never fire and landscape runs after it. Reading 1 (chosen): a recent change (T-5562 weekly usage horizon, T-5837 spawn chokepoint, 675db915d known-red shape, or later) changed how the second session finds or gates claude; find it by bisect and fix the code or the test, whichever is wrong. Reading 2: the weekly landscape job is date-dependent (today is Sunday); ruled out as the whole story, it does not explain the missing seen file.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_night.NightGuards passes on every weekday (the test pins its clock if landscape's due-ness depends on it), and the second session runs the claude on PATH so spend and usage stops fire — verify with `python3 plugin/tests/run.py test_night`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: git bisect run with `python3 plugin/tests/run.py test_night -k NightGuards` from 2026-11-20's trunk to HEAD, read the culprit diff, fix the root cause (the second session must still run the claude on PATH, or the test's fixture must satisfy the new gate the culprit added, with the gate's intent kept). fails if: the class was already red before 11-20 (then read the night code directly). 2) Pin the clock in the test so landscape is never due. fails if: the second session still never runs the stub (the breaker test stays red). 3) Do less: mark the class known red. fails if: it hides a real regression in the night's spend stop. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] bisect the red to its commit and record the culprit and why in the brief's Log
2. [x] fix the root cause test-first; pin the clock if the weekly job's due-ness is date-dependent
3. [x] run test_night whole plus the culprit commit's own test classes
## Resume here
## Docs impact
none: test only
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_night 2>&1 | tail -40` → exit 0 · Ran 86 tests in 14.1s (28 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, NightInstall 3s; cpu 36.0 s) / OK [ran] [tree 0c1829d22d07] [world c30dcdb9a4] (2026-11-22T22:43:12Z)
- (step 1) `python3 plugin/tests/run.py test_night 2>&1 | tail -40` → exit 0 · Ran 86 tests in 14.1s (28 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, NightInstall 3s; cpu 36.0 s) / OK [ran] [tree 0c1829d22d07] [world c30dcdb9a4] (2026-11-22T22:43:12Z)
- `python3 plugin/tests/run.py test_night -k NightGuards` → exit 0 · Ran 6 tests in 5.0s (1 jobs, 16 at a time; slowest: NightGuards 1s; cpu 4.5 s) / OK (start tree + this task's tests) [ran] [tree 0c1829d22d07] [world c30dcdb9a4] (2026-11-22T22:43:27Z)
- `python3 plugin/tests/run.py test_night -k NightGuards` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: NightGuards 1s; cpu 1.6 s) / OK [ran] [tree 0c1829d22d07] [world c30dcdb9a4] (2026-11-22T22:43:27Z)
- (step 3) `python3 plugin/tests/run.py test_night test_second test_child_launch` → ✗ exit 1 · Ran 97 tests in 50.9s (58 jobs, 16 at a time; slowest: Session 19s, LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_w … d_every_reason_is_a_sentence 9s; cpu 84.7 s; waited 9 s of 51 s wall for a slot (17%), 58 s summed over jobs); 71 more green in the cache / FAILED (9 classes: test_second.RivalSplit, test_second.Session, test_second.Rival.test_focus_waits_for_an_unstarted_L_plan_until_the_rival_is_read_and_answered, test_second.Rival.test_a_hand_typed_section_or_an_empty_reply_does_not_clear_the_gate, test_second.Rival.test_each_list_keeps_four_items, +4 more) [ran] [tree 0c1829d22d07] [world c30dcdb9a4] (2026-11-22T22:44:19Z)
- (ac 1) `python3 plugin/tests/run.py test_night test_second test_child_launch 2>&1 | tail -30` → exit 0 · Ran 162 tests in 69.4s (74 jobs, 16 at a time; slowest: LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 9s, LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 9s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 6s; cpu 96.2 s; waited 38 s of 69 s wall for a slot (55%), 244 s summed over jobs) / OK [ran] [tree 66db882de4c2] [world c30dcdb9a4] (2026-11-22T22:46:27Z)
- (step 1) `python3 plugin/tests/run.py test_night -k NightGuards` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 16 at a time; slowest: NightGuards 2s; cpu 2.5 s) / OK · ran in lane .claude/worktrees/agent-a5681f77fa5662ef6 [ran] [tree 66db882de4c2] [world c30dcdb9a4] (2026-11-22T22:48:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 66db882de4c2] (2026-11-26T00:02:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 66db882de4c2] (2026-11-26T00:02:14Z)
- (ac 1) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 39 tests in 19.7s (19 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 2s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 2s, NightTimers 2s; cpu 32.5 s); 62 more green in the cache / OK [ran] [tree 8c7885162092] [world c30dcdb9a4] (2026-11-26T00:16:01Z)
- (step 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 39 tests in 19.7s (19 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 2s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 2s, NightTimers 2s; cpu 32.5 s); 62 more green in the cache / OK [ran] [tree 8c7885162092] [world c30dcdb9a4] (2026-11-26T00:16:01Z)
- (step 3) `python3 plugin/tests/run.py test_night test_second test_child_launch` → exit 0 · Ran 49 tests in 29.3s (27 jobs, 16 at a time; slowest: Reviewed.test_second_look_a_claim_that_does_not_hold_is_dropped_and_journaled 2s, Rival.test_gate_on_an_ordinary_S_M_and_L_plan_reach_ready_after_the_rival_read 2s, RivalSplit 2s; cpu 43.1 s); 159 more green in the cache / OK [ran] [tree 8c7885162092] [world c30dcdb9a4] (2026-11-26T00:16:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cac1086d)` → as recorded before the merge, after lane tip 7cac1086d [tree 8c7885162092] (2026-11-26T00:16:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cac1086d)` → as recorded before the merge, after lane tip 7cac1086d [tree 8c7885162092] (2026-11-26T00:16:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cac1086d)` → as recorded before the merge, after lane tip 7cac1086d [tree 8c7885162092] (2026-11-26T00:16:01Z)
## Log
- 2026-11-22T22:41:02Z created
- 2026-11-22T22:42:06Z set priority=urgent, scope=['plugin/tests/test_night.py', 'plugin/lib/sampo/night.py']
- 2026-11-22T22:42:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6017.builder.md
- 2026-11-22T22:42:15Z focused
- 2026-11-22T22:42:15Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-22T22:47:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T22:48:58Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T22:58:07Z merged worktree-agent-a5681f77fa5662ef6 in merge train
- 2026-11-26T00:14:59Z scope: widened by the lane diff reviewed and merged at tip 7cac1086d (land)
- 2026-11-26T00:16:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T00:16:11Z done
- 2026-11-26T00:16:11Z land: close commit pending
- 2026-11-26T00:16:19Z committed 967d1a1e3 (1 file)
- 2026-11-26T00:16:20Z land: close committed
- 2026-11-26T00:16:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5681f77fa5662ef6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-4269 [PERFORMANCE M, done, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once — lesson: A verdict tha…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_night.py, plugin/tests/test_spar.py
## Close fields
CHANGELOG: test_night.NightGuards and test_second make their CLAUDE_CONFIG_DIR under the headless launcher's safe root (helpers.safe_config_dir) instead of /tmp, which the T-5706 launcher refuses, so the stub claude runs again and the night's spend and usage stops are tested (T-6017).
TITLE: Test fixtures: config dir under the launcher's safe root (T-6017)
LESSON: A hardening that refuses a path class (world-writable ancestors) breaks every test fixture built under /tmp; its commit must grep the tests that name the guarded env var.
NUMBERS: test_night 3 red → 0, test_second 9 classes red → 0 (run.py)
DOCS: none: test only
WHY-NOT-CAUGHT: T-5706 landed without running test_night or test_second, which reach the launcher through fm night and fm second; the affected check maps by file, not by launcher callers
LENSES: cost: one mkdtemp and rmtree per setUp x about 90 tests x ~100 agents, negligible; error: no safe root skips the test and the launcher's refusal is untouched; races: none, each dir is unique and removed by addCleanup; test: test_night.NightGuards.test_spend_past_the_limit_stops_the_night, which fails on the start tree with the old /tmp fixture; input: no untrusted text, the dir name comes from mkdtemp under safe_root
## Regression test
none as red→green by prove: the fix is the test fixture itself (start tree + new test also passes). Red was observed on trunk 2026-11-22 16:33 (python3 plugin/tests/run.py test_night -k NightGuards: FAILED, 3 of 6: landscape ran after second session; seen file missing) and test_second 9 classes; green in the lane (step 1 evidence). The regression guard is NightGuards itself, which fails whenever the launcher refuses the fixture's config dir.
## Measurements
test_night 3 red → 0, test_second 9 classes red → 0 (run.py)
## Why not caught
T-5706 landed without running test_night or test_second, which reach the launcher through fm night and fm second; the affected check maps by file, not by launcher callers
## Lessons
- A hardening that refuses a path class (world-writable ancestors) breaks every test fixture built under /tmp; its commit must grep the tests that name the guarded env var.
## Files touched
- .fm-scratch/probe.py
- plugin/tests/test_night.py
- plugin/tests/helpers.py
- plugin/tests/test_second.py
