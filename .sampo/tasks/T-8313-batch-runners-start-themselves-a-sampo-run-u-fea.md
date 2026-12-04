---
id: T-8313
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/watch.py, plugin/bin/sampo, plugin/lib/sampo/serve.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py, plugin/tests/test_sentinel.py, plugin/tests/test_run_service_watch.py, docs/map/ops-3.md]
depends_on: []
source: discovered
created: 2026-11-29T23:25:46Z
updated: 2026-12-02T21:02:22Z
asked: derived
batch: [T-6475, T-7456]
inferred_deps: [T-7060]
inferred_why: T-7060: named in its request
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T18:27:04Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T18:27:10Z
plan0_scope: [plugin/lib/sampo/watch.py, plugin/bin/sampo]
builder_model: haiku
review_tree: 886706fc0e4e
changes_asked: a03b89a13003d818f
changes_asked_at: 2026-12-02T19:11:27Z
changes_asked_tree: 3d73ee805ceb
ptier: normal
ptier_why: claimed M; 6 files; 289 changed lines; no linked test for plugin/lib/sampo/sentinel.py, plugin/lib/sampo/serve.py
verified: strong
unproven: [docs, meaning]
builder_returned: 2026-12-02T19:24:56Z
returned_tip: 1382a729be8e1822d584f89864e274a737035ec9
deferred_to: T-10179
deferred_tree: 886706fc0e4e
reviewed_tip: 1382a729be8e1822d584f89864e274a737035ec9
accepted_tip: 1382a729be8e1822d584f89864e274a737035ec9
accepted_at: 1796239846.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T21:02:09Z
---
# Batch: Runners start themselves: a sampo-run u…; FEATURE: wire sampo pipewatch run into …
## Raw request
> T-6475: FEATURE: runners start themselves: a sampo-run user service (or the drive/Stop hook) keeps one sampo run going whenever the queue has runnable work and usage pace allows, restarts it after a crash, reboot or reset, and stops on sampo pause; today a run only exists if the lead starts it by hand
> T-7456: FEATURE: wire sampo pipewatch run into a long-lived unit or the queue runner so the watch runs without a manual start (T-7060 intent lens); until then a breakage is known only while a pipewatch run is up
## Interpretation
Reading 1: do T-6475, T-7456 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8313. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6475: Runners start themselves: a sampo-run user service (or the drive/Stop hook) keeps one… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] T-7456: FEATURE: wire sampo pipewatch run into a long-lived unit or the queue runner so the… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1. use what exists: a systemd user unit that runs sampo run with Restart=on-failure, gated by the pause state, with sampo pipewatch run wired into the same unit; fails if: the unit cannot read the pause state at start. 2. a drive or Stop hook that starts a run when work is queued; likely outcome: runs start only per session, so a reboot or crash leaves nothing running. 3. do less: document the manual start and leave both features off; likely outcome: no runner restarts itself. Choice 1 (60%): the unit covers restart after a crash, reboot or reset, and one unit carries the pipewatch run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_ui_cache.py, plugin/lib/sampo/cli.py; past FIXes T-8380.
## Execution prompt
## Steps
1. [x] T-6475: Runners start themselves: a sampo-run user service (or the drive/Stop hook) keeps one…
2. [x] T-7456: FEATURE: wire sampo pipewatch run into a long-lived unit or the queue runner so the…
## Resume here
<!-- auto -->
- 2026-12-02T19:10:09Z steps 2/2 done
- git: foreman/T-8313; 6 uncommitted: docs/map/ops-3.md, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/serve.py, plugin/tests/test_sentinel.py, plugin/tests/test_serve.py, plugin/tests/test_run_service_watch.py
- failures met: terminated timeout 0 python0 -m unittest plugin.tests.test_run_service_watch plugin.tests…; workflows
## Docs impact
docs/map/ops-3.md: the run unit pairs with the pipewatch unit; the T-6475 restart rule (exit 0 restarts only with runnable work; 75 and pause never)
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_run_service_watch` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 14 at a time; slowest: ; cpu 5.2 s); 6 more green in the cache / OK [ran] [tree 3d73ee805ceb] [world c30dcdb9a4] (2026-12-02T19:01:51Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel test_run_service_watch test_uninstall_run_units` → exit 0 · Ran 1 tests in 18.3s (1 jobs, 14 at a time; slowest: VerifyStrength 2s; cpu 13.8 s); 105 more green in the cache / OK [ran] [tree 3d73ee805ceb] [world c30dcdb9a4] (2026-12-02T19:02:13Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 124 tests in 657.5s (87 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ClosedUnmerged 2s; cpu 70.9 s; waited 635 s of 658 s wall for a slot (97%), 6293 s summed over jobs; left free slots to others: a priority run 15 s of 658 s wall); 7 more green in the cache / OK [ran] [tree c3b472fa99f7] [world c30dcdb9a4] (2026-12-02T19:13:16Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel test_run_service_watch test_uninstall_run_units` → exit 0 · Ran 1 tests in 23.9s (1 jobs, 14 at a time; slowest: VerifyStrength 2s; cpu 14.3 s); 106 more green in the cache / OK [ran] [tree c3b472fa99f7] [world c30dcdb9a4] (2026-12-02T19:14:09Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 17.6s (0 jobs, 14 at a time; slowest: ; cpu 12.5 s); 131 more green in the cache / OK [ran] [tree c3b472fa99f7] [world c30dcdb9a4] (2026-12-02T19:14:32Z)
- (audit intent) `sampo:fm-reviewer, one combined pass (pre-fix diff)` → Covers T-6475 and T-7456: the run unit, the restart rule and the paired watch unit are present and reach the user's ask. Gap found and kept open: usage pace shapes fit mode but does not gate the restart (decided, recorded). AC verify command does not exercise the feature; the feature tests are recorded as step evidence. [tree c3b472fa99f7] (2026-12-02T19:14:57Z)
- (audit adversary) `sampo:fm-reviewer, one combined pass (pre-fix diff)` → HIGH: a capped run exits 0 and restarts with a fresh cap (serve.py run_service_on). FIXED after this review: --max-usd/--stall-usd are refused at 'on', test_a_spend_cap_is_refused_because_each_restart_would_get_a_fresh_one (red then green). Destructive sinks cleared by the reviewer (sentinel.py:715, :730; serve.py:212, :400, :484, :3273). killsafe refuses pid <= 1. [tree c3b472fa99f7] (2026-12-02T19:14:59Z)
- (audit edge) `sampo:fm-reviewer, one combined pass (pre-fix diff)` → Restart and cap paths checked: no verified finding. _run_flags consistent with the top-level parser (cli.py -p/--project only). Not checked: slug validation outside the diff's inputs; no TTY and linger paths were not exercised here. [tree c3b472fa99f7] (2026-12-02T19:15:00Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T19:14:32Z [ran] [tree c3b472fa99f7] [world c30dcdb9a4] (2026-12-02T19:16:01Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T19:14:32Z [ran] [tree c3b472fa99f7] [world c30dcdb9a4] (2026-12-02T19:16:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aec9a51c6890] (2026-12-02T19:22:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 886706fc0e4e] (2026-12-02T19:25:03Z)
- (audit intent) `fm audit run (findings deferred to T-10179)` → ok [tree 886706fc0e4e] (2026-12-02T19:25:04Z)
- (audit edge) `fm audit run (findings deferred to T-10179)` → ok [tree 886706fc0e4e] (2026-12-02T19:25:06Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 88 tests in 71.9s (80 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 2s; cpu 55.5 s; waited 38 s of 72 s wall for a slot (53%), 433 s summed over jobs; left free slots to others: a priority run 3 s of 72 s wall); 43 more green in the cache / OK [ran] [tree 886706fc0e4e50523cddf7c7e20c583d2447c889] [world c30dcdb9a4] (2026-12-02T19:26:32Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 19.5s (0 jobs, 14 at a time; slowest: ; cpu 12.8 s); 131 more green in the cache / OK [ran] [tree 886706fc0e4e50523cddf7c7e20c583d2447c889] [world c30dcdb9a4] (2026-12-02T19:26:32Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 886706fc0e4e] (2026-12-02T19:30:03Z)
- (audit intent) `fm audit run (findings deferred to T-10179)` → ok [tree 886706fc0e4e] (2026-12-02T19:30:05Z)
- (audit edge) `fm audit run (findings deferred to T-10179)` → ok [tree 886706fc0e4e] (2026-12-02T19:30:06Z)
## Log
- 2026-11-29T23:25:46Z created
- 2026-12-01T03:40:07Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:40:34Z planning pass: scope plugin/lib/sampo/watch.py, plugin/bin/sampo
- 2026-12-02T18:27:04Z lane: ~/.claude/foreman.lanes/T-8313 on foreman/T-8313
- 2026-12-02T18:27:10Z focused
- 2026-12-02T18:27:10Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T18:27:43Z focused
- 2026-12-02T18:33:34Z set scope=['plugin/lib/sampo/watch.py', 'plugin/bin/sampo', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_sentinel.py', 'plugin/tests/test_run_service_watch.py']
- 2026-12-02T18:33:37Z scope widened: serve.py (restore sampo run --service: the verb was retired by T-7848 on a premise the 2026-11-29 decision calls wrong), sentinel.py (watch wired in; clean-exit restart rule), cli.py help, tests. Reason: T-6475 needs the unit; T-7456 needs the watch unit started with it
- 2026-12-02T18:47:21Z set scope=['plugin/lib/sampo/watch.py', 'plugin/bin/sampo', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_sentinel.py', 'plugin/tests/test_run_service_watch.py', 'docs/map/ops-3.md']
- 2026-12-02T18:47:22Z scope widened: docs/map/ops-3.md describes the run unit; updated to say on also enables the watch unit (T-7456) and the T-6475 restart rule
- 2026-12-02T19:16:34Z done
- 2026-12-02T19:16:51Z committed 5840bc8d5d (7 files)
- 2026-12-02T19:24:56Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:09Z merged foreman/T-8313 in merge train
- 2026-12-02T21:02:22Z lane removed: ~/.claude/foreman.lanes/T-8313
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6658 [FEATURE M, blocked, 3 steps] Batch: A child task's close checks off the par…; The land closes a merged task without a…; Headless lane runs: the lane… — lesson: A…
- T-7466 [FIX M, blocked, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spe…
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- decision 2026-11-27: a deliberate stop (fm pause --now) exits 4 (STOPPED_EXIT); the unit sets RestartPreventExitStatus=4, so after a pause the queue stays down until fm …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit_run.py, plugin/tests/test_bench.py, plugin/tests/test_bench_family.py, plugin/tests/test_bench_ho…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/watch.py; re-ground the plan against them before editing
## Lessons
- A run that stops on its own cap exits 0, which a restart policy reads as a clean finish: a unit that restarts on exit 0 must not carry a per-run limit
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_sentinel.py
- plugin/tests/test_run_service_watch.py
- plugin/lib/sampo/sentinel.py
- plugin/tests/test_serve.py
- docs/map/ops-3.md
