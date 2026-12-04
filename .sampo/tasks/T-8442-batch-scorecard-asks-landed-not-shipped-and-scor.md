---
id: T-8442
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/scorecard.py, plugin/tests/test_scorecard.py, plugin/tests/test_watchdog.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:19Z
updated: 2026-11-30T19:23:46Z
asked: derived
batch: [T-7760, T-7906]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_scorecard]
base: 6878e5041315ac8f893bdc137d458ed9b84eac17
base_tree: 3edaaf4fb53122279112ad2618b3c17d7547dd41
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T09:40:22Z
plan0_scope: [plugin/lib/sampo/scorecard.py, plugin/tests/test_scorecard.py]
builder_model: haiku
review_tree: 474c31f844fc
changes_asked: aa64e396f9ee6fc98
changes_asked_at: 2026-11-30T11:49:38Z
changes_asked_tree: 101b9b55cc47
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/scorecard.py
verified: strong
unproven: [meaning]
reviewed_tip: 717473f525d44665e00e00696bd4969029fc1b4c
accepted_tip: 717473f525d44665e00e00696bd4969029fc1b4c
accepted_at: 1796040887.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T12:30:15Z
lane_stop_tip: 00bbdfcd4659cd85be35519d27110160e0107353
recoveries: [run_unfinished@2026-11-30T11:31:58Z]
builder_returned: 2026-11-30T11:56:08Z
returned_tip: 00bbdfcd4659cd85be35519d27110160e0107353
---
# Batch: Scorecard: asks, landed-not-shipped and…; Scorecard: asks, landed-not-shipped and…
## Raw request
> T-7760: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks (oldest 1086 h) need the user's answers; 185 unshipped commits (oldest 48 h) need a publish grant to ship; 142 avoidable steers of 264 read in 7 days need their causes worked (sampo steermeter)
> T-7906: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks (oldest 1086 h) need the user's answers; 185 unshipped commits (oldest 48 h) need a publish grant to ship; 142 avoidable steers of 264 read in 7 days need their causes worked (sampo steermeter)
> (a follow-up captured on T-6745)
## Interpretation
Reading 1: do T-7760, T-7906 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8442. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7760: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks… works — verify with `python3 plugin/tests/run.py test_scorecard_backlog`
- [x] T-7906: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks… works — verify with `python3 plugin/tests/run.py test_scorecard_steers`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the three counts to the existing scorecard with the thresholds from T-6745, each pointing to its existing action command. fails if: the counts do not refresh on each call. 2. new dashboard page. fails if: it duplicates the scorecard and drifts from it. 3. do less: print the counts only, with no causes. likely outcome: the 142 avoidable steers stay unworked. Choice 1 (70%): extending the scorecard is the cheapest path, and the causes are a follow-up that the counts do not require.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py; past FIXes T-6745.
## Execution prompt
## Steps
1. [x] T-7760: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks…
2. [x] T-7906: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks…
## Resume here
## Docs impact
none: no doc describes the verb's line format; the drift task text is agent-facing
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_scorecard -k backlog` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 4.9 s) / OK [ran] [tree 7626e8cfc385] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (step 2) `python3 -m unittest plugin.tests.test_scorecard -k steers` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree 7626e8cfc385] [world c30dcdb9a4] (2026-11-30T09:43:32Z)
- (step 1) `python3 plugin/tests/run.py test_scorecard_backlog` → exit 0 · Ran 0 tests in 9.0s (0 jobs, 16 at a time; slowest: ; cpu 8.8 s); 31 more green in the cache / OK [ran] [tree 66f12d71e4ca] [world c30dcdb9a4] (2026-11-30T09:48:05Z)
- (step 2) `python3 plugin/tests/run.py test_scorecard_steers` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 31 more green in the cache / OK [ran] [tree 66f12d71e4ca] [world c30dcdb9a4] (2026-11-30T09:48:18Z)
- (step 1) `python3 -m unittest plugin.tests.test_scorecard -k test_scorecard_backlog` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 66f12d71e4ca] [world c30dcdb9a4] (2026-11-30T09:48:45Z)
- (step 2) `python3 -m unittest plugin.tests.test_scorecard -k test_scorecard_steers` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 66f12d71e4ca] [world c30dcdb9a4] (2026-11-30T09:48:47Z)
- (step 1) `python3 -m unittest plugin.tests.test_scorecard` → exit 0 · Ran 1 tests in 13.7s (1 jobs, 16 at a time; slowest: GenesisDraft 1s; cpu 13.0 s); 31 more green in the cache / OK [ran] [tree 66f12d71e4ca] [world c30dcdb9a4] (2026-11-30T09:49:03Z)
- (audit intent) `fm-reviewer round 2 read the diff against the brief and the criteria` → clean after fixes: grant note added to the shipped hint; key-set test allows the action key; wording fixed. Open, not fixed: held-branch concerns hint has no assertion (low); asks ignores its briefs argument (pre-existing, captured) [tree 50ead458bb7f] (2026-11-30T09:51:49Z)
- (audit adversary) `fm-reviewer round 2: input and sinks read` → no findings: new strings are constants; fid is a brief id, not untrusted text [tree 50ead458bb7f] (2026-11-30T09:51:49Z)
- (ac 1) `python3 plugin/tests/run.py test_scorecard_backlog` → exit 0 · Ran 0 tests in 14.5s (0 jobs, 16 at a time; slowest: ; cpu 13.7 s); 31 more green in the cache / OK [ran] [tree 50ead458bb7f] [world c30dcdb9a4] (2026-11-30T09:52:39Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard_steers` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 31 more green in the cache / OK [ran] [tree 50ead458bb7f] [world c30dcdb9a4] (2026-11-30T09:52:39Z)
- (ac 1) `python3 plugin/tests/run.py test_scorecard_backlog` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 12.2 s); 31 more green in the cache / OK [ran] [tree dc19f37a6c1448672f3b0c495aa0983e6d0e1530] [world c30dcdb9a4] (2026-11-30T09:59:17Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard_steers` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.7 s); 31 more green in the cache / OK [ran] [tree dc19f37a6c1448672f3b0c495aa0983e6d0e1530] [world c30dcdb9a4] (2026-11-30T09:59:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dc19f37a6c14] (2026-11-30T10:01:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dc19f37a6c14] (2026-11-30T10:01:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree dc19f37a6c14] (2026-11-30T10:01:16Z)
- (step 2) `python3 -m unittest plugin.tests.test_watchdog plugin.tests.test_scorecard` → exit 0 · Ran 89 tests in 31.5s (11 jobs, 16 at a time; slowest: Scorecard 4s, Ticks 1s, GenesisDraft 1s; cpu 25.7 s; waited 10 s of 32 s wall for a slot (31%), 19 s summed over jobs) / OK [ran] [tree 101b9b55cc47] [world c30dcdb9a4] (2026-11-30T11:46:57Z)
- (audit intent) `sampo:fm-reviewer` → round 1: 2 medium fixed or decided, rest noted; see T-8442-review [tree 474c31f844fc] (2026-11-30T11:50:14Z)
- (audit adversary) `sampo:fm-reviewer` → ok: new strings are constants; brief id already printed [tree 474c31f844fc] (2026-11-30T11:50:14Z)
- (audit edge) `sampo:fm-reviewer` → ok: no new env, state read or write; 88/88 tests pass [tree 474c31f844fc] (2026-11-30T11:50:15Z)
- (step 2) `python3 -m unittest plugin.tests.test_watchdog plugin.tests.test_scorecard` → exit 0 · Ran 32 tests in 19.4s (2 jobs, 16 at a time; slowest: Scorecard 3s, GenesisDraft 1s; cpu 18.3 s); 57 more green in the cache / OK [ran] [tree 474c31f844fc] [world c30dcdb9a4] (2026-11-30T11:50:39Z)
- (audit intent) `intent, adversary, edge via sampo:fm-reviewer; watchdog and scorecard suites green (88/88)` → 2 medium fixed or decided (asks action names the answer command; watchdog test kept, decision recorded), text-only criteria noted [tree 474c31f844fc] (2026-11-30T11:50:53Z)
- (audit adversary) `intent, adversary, edge via sampo:fm-reviewer; watchdog and scorecard suites green (88/88)` → ok, constants only [tree 474c31f844fc] (2026-11-30T11:50:53Z)
- (audit edge) `intent, adversary, edge via sampo:fm-reviewer; watchdog and scorecard suites green (88/88)` → ok, no new env, state read or write [tree 474c31f844fc] (2026-11-30T11:50:53Z)
- (ac 1) `python3 plugin/tests/run.py test_scorecard_backlog` → exit 0 · Ran 0 tests in 9.1s (0 jobs, 16 at a time; slowest: ; cpu 8.8 s); 31 more green in the cache / OK [ran] [tree 474c31f844fc6c76214fd46f85ff30a2282673af] [world c30dcdb9a4] (2026-11-30T11:56:28Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard_steers` → exit 0 · Ran 0 tests in 9.5s (0 jobs, 16 at a time; slowest: ; cpu 9.2 s); 31 more green in the cache / OK [ran] [tree 474c31f844fc6c76214fd46f85ff30a2282673af] [world c30dcdb9a4] (2026-11-30T11:56:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 474c31f844fc] (2026-11-30T11:58:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 474c31f844fc] (2026-11-30T11:58:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 474c31f844fc] (2026-11-30T11:58:02Z)
- (audit edge) `merged trunk, test_watchdog taken from trunk because T-6725 fixed the same hoist tests, ran test_watchdog and test_scorecard in the lane` → 32 ran, 57 cached green, OK [tree b75311a3574b] (2026-11-30T12:14:44Z)
- (audit intent) `read the scorecard diff: a measure past its bar names the command to look at, asks names concerns answer or task show by its oldest id` → matches the task, only failing rows carry an action [tree b75311a3574b] (2026-11-30T12:14:45Z)
## Log
- 2026-11-29T23:28:19Z created
- 2026-11-30T08:42:16Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:42:34Z planning pass: scope plugin/lib/sampo/scorecard.py, plugin/tests/test_scorecard.py
- 2026-11-30T09:40:20Z lane: ~/.claude/foreman.lanes/T-8442 on foreman/T-8442
- 2026-11-30T09:40:22Z focused
- 2026-11-30T09:40:22Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T09:52:50Z done
- 2026-11-30T09:52:58Z committed 7e49f1452c (3 files)
- 2026-11-30T09:58:24Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:43:44Z left out of a merge train: its merge turns the repo-shape classes red (test_watchdog.Ticks)
- 2026-11-30T10:43:46Z land: parked: its merge turns the repo-shape classes red (test_watchdog.Ticks)
- 2026-11-30T11:46:21Z scope widened to plugin/tests/test_watchdog.py: land parked red_after_merge on Ticks.test_a_crossed_stage / test_a_hoisted_task / test_a_stage_with_no_open_task (3 errors). Cause: 68e9b25b53 removed idle as a crossing, so these hoist tests never reach a hoist; the third stub lacked status. Fixed in test only: idle reached via a regressed outcome (40 returned, none landed); stub gets status/priority/meta. Trunk foreman/build has the same file and the same 3 reds.
- 2026-11-30T11:46:24Z set scope=['plugin/lib/sampo/scorecard.py', 'plugin/tests/test_scorecard.py', 'plugin/tests/test_watchdog.py']
- 2026-11-30T11:50:48Z scope: CHANGELOG.md gets the task's one-line entry at close (finish writes it, as the prior commit's +1 line did)
- 2026-11-30T11:51:07Z done
- 2026-11-30T11:51:18Z committed 00bbdfcd46 (2 files)
- 2026-11-30T11:56:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:01:48Z land: parked: conflicts with foreman/build: plugin/tests/test_watchdog.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T12:30:15Z merged foreman/T-8442 in merge train
- 2026-11-30T19:23:46Z lane removed: ~/.claude/foreman.lanes/T-8442
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6745 [FIX M, done, 6 steps] Batch: - `lanes.finished_lanes` and `stop_caus…; Scorecard: user asks not landed is past…; Scorecard: landed not shippe… — lesson: a thresh…
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- decision 2026-11-28: T-6745: the scorecard bars stay the task's own (the bar tests lock both sides); the live misses are not code defects, so no measure is moved in this…
- similar finished tasks took 2–6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_scorecard.py
## Lessons
- a measure past its bar names the command to look at in its line and drift task; the acceptance selectors match test ids by substring, so test names must carry the criteria's tokens; ship's hint names the publish grant
- a land red on a test file: check the trunk copy before blaming the lane; stale hoist tests need a regressed outcome, not an idle crossing
## Files touched
- plugin/lib/sampo/scorecard.py
- plugin/tests/test_scorecard.py
- CHANGELOG.md
- plugin/tests/test_watchdog.py
