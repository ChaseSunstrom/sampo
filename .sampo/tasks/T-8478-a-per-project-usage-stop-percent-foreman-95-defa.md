---
id: T-8478
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/cli.py, plugin/defaults.json, plugin/native/crates/sampo-fast/src/main.rs]
depends_on: []
source: user
created: 2026-11-30T00:19:03Z
updated: 2026-12-02T05:39:33Z
asked: verbatim
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: e282ec20a8a98128c129db5f60c125b87282ef8f
base_tree: 0533db89f0a1015b186c54bf2997b08882a24d37
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-01T19:28:47Z
plan0_scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/cli.py, plugin/defaults.json]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 4 files; 87 changed lines; no linked test for plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/pilotsig.py
verified: strong
review_tree: d38487b005d0
deferred_to: T-9861
deferred_tree: d38487b005d0
reviewed_tip: 9d5e79249aeb6bc07f206a3c42e8f726824f0bfc
accepted_tip: 9d5e79249aeb6bc07f206a3c42e8f726824f0bfc
accepted_at: 1796186626.9
pilot_reason: 
lane_stop: merged 2026-12-02T05:35:25Z
lane_stop_tip: 7ad032842ea61c682e6e6970817b4b81dfe17953
recoveries: [run_unfinished@2026-12-01T20:53:09Z, run_unfinished@2026-12-02T00:30:55Z]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T21:42:11Z
changes_asked_tree: eb9cfccfb0c4
pilot_tip: 786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_inputs: 75f8a8aec83cc0cfe71b4a7a300c0da59777084f1ba1ef2ee346ae2bbab4c86c
pilot_code: 953cd67d7267
pilot_ok: [edge:786b0c0796d4791ed5b67db5ddbe41acfc907de3]
dead_ask_said: 786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_for: tip:786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_exc_tip: 786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_exc_tries: 3
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:46:06Z
pilot_done_at: 2026-12-02T01:28:51Z
pilot_done_for: tip:786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_done_tip: 786b0c0796d4791ed5b67db5ddbe41acfc907de3
pilot_outcome: accepted
resume_model: sonnet
builder_returned: 2026-12-02T02:33:28Z
returned_tip: 9d92155758834ad4d596bbd86f6f93a487f06079
run_kept: ~/.claude/foreman.lanes/T-8478
resume_why: the land parked the lane: red_after_merge
---
# A per-project usage stop percent (foreman: 95, default 80): pilotsig.BUDGET_STOP…
## Raw request
> FEATURE: a per-project usage stop percent (foreman: 95, default 80): pilotsig.BUDGET_STOP (pilotsig.py:57, budget_high), budget.usage_high's 80% weekly (budget.py:424), subagent_pause and the pace hold read it from the project's budget settings, and pace counts both accounts' windows (T-6403). User 2026-11-29: 'we don't need to slow down at 80% usage here, for this specific project, only at like 95%'
## Interpretation
Reading 1: the 80% usage stop should be a per-project setting, 95 for foreman, read at every site that holds at 80. Reading 2: change the constant to 95 for all projects: ruled out because other projects keep the default.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the project's stop percent at 95 no headless run is refused at 85% usage, and the default project still stops at 80 — verify with `python3 plugin/tests/run.py test_budget -k StopPercent`
- [x] the pilot and runner tests stay green — verify with `python3 plugin/tests/run.py test_budget test_pilotsig test_serve`
## Non-goals
## Approach (options → choice → why)
1) do less: change BUDGET_STOP to 95; fails if other projects lose their 80 stop and the other three sites still hold at 80. 2) use what exists: project meta already carries settings (builders, mode); add budget.stop_percent(p) read from it and use it in pilotsig.budget_high, budget.usage_high, budget.subagent_pause and serve._ahead_of_pace; likely outcome: foreman runs to 95. 3) an env override; fails the rule against FOREMAN_PILOT_* style overrides. Choice 2 (85%), set through a sampo verb, never by writing state by hand.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_audit.py, plugin/tests/test_lanepilot_trigger.py; past FIXes T-5899, T-6188, T-6677, T-6711, T-6723.
## Execution prompt
## Steps
1. [x] add budget.stop_percent(p) and its setter verb, use it at the four sites, test first
## Resume here
## Docs impact
CHANGELOG entry and Docs impact section
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_budget -k StopPercent 2>&1 | tail -30` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 6.7 s) / OK [ran] [tree d76522cf989d] [world c30dcdb9a4] (2026-12-01T19:31:14Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_budget -k StopPercent 2>&1 | tail -30` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 6.7 s) / OK [ran] [tree d76522cf989d] [world c30dcdb9a4] (2026-12-01T19:31:14Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 129 tests in 209.4s (92 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, ChangesAskedRelay 1s; cpu 53.8 s; waited 192 s of 209 s wall for a slot (92%), 2000 s summed over jobs; left free slots to others: a priority run 27 s of 209 s wall) / OK [ran] [tree 4816990c11bc] [world c30dcdb9a4] (2026-12-01T19:48:33Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k StopPercent` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 1.4 s) / OK [ran] [tree 4816990c11bc] [world c30dcdb9a4] (2026-12-01T19:54:17Z)
- (ac 2) `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 145 tests in 313.1s (131 jobs, 14 at a time; slowest: Agents 17s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 11s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s; cpu 204.5 s; waited 281 s of 313 s wall for a slot (90%), 3482 s summed over jobs; left free slots to others: a priority run 36 s of 313 s wall); 180 more green in the cache / OK [ran] [tree 4816990c11bc] [world c30dcdb9a4] (2026-12-01T19:54:17Z)
- (audit intent) `budget.py stop_percent + set_stop_percent, usage_high and subagent_pause (bounds shift by offset, defaults unchanged), pilotsig.budget_high(p) at both sites, cli --stop-percent; test_budget (incl. StopPercent) 26 OK, test_pilotsig+test_serve OK (311 with budget), test_lanepilot_trigger 129 OK` → the project's stop percent (95 for foreman) is read at usage_high, subagent_pause and budget_high; the default 80 and 75/90 bounds are unchanged [tree 4816990c11bc] (2026-12-01T19:54:17Z)
- (audit adversary) `budget.py stop_percent + set_stop_percent, usage_high and subagent_pause (bounds shift by offset, defaults unchanged), pilotsig.budget_high(p) at both sites, cli --stop-percent; test_budget (incl. StopPercent) 26 OK, test_pilotsig+test_serve OK (311 with budget), test_lanepilot_trigger 129 OK` → nan, 0, 101 and booleans are refused and leave the stored value; no project falls back to 80 [tree 4816990c11bc] (2026-12-01T19:54:17Z)
- (audit edge) `budget.py stop_percent + set_stop_percent, usage_high and subagent_pause (bounds shift by offset, defaults unchanged), pilotsig.budget_high(p) at both sites, cli --stop-percent; test_budget (incl. StopPercent) 26 OK, test_pilotsig+test_serve OK (311 with budget), test_lanepilot_trigger 129 OK` → the horizon pace hold is ratio-based and unchanged; serve._ahead_of_pace reaches the change through degrade [tree 4816990c11bc] (2026-12-01T19:54:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7f59984b6657] (2026-12-01T19:58:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 91252309abf5] (2026-12-01T20:00:30Z)
- (audit intent) `fm audit run (findings deferred to T-9658)` → ok [tree 91252309abf5] (2026-12-01T20:00:31Z)
- (audit edge) `fm audit run (findings deferred to T-9658)` → ok [tree 91252309abf5] (2026-12-01T20:00:32Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k StopPercent` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 1.6 s) / OK [ran] [tree 91252309abf568073683e2e84841b63d32fc6760] [world c30dcdb9a4] (2026-12-01T20:14:16Z)
- (ac 2) `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 165 tests in 387.5s (131 jobs, 14 at a time; slowest: Agents 15s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s; cpu 203.5 s; waited 355 s of 388 s wall for a slot (92%), 4551 s summed over jobs; left free slots to others: a priority run 65 s of 388 s wall); 160 more green in the cache / OK [ran] [tree 91252309abf568073683e2e84841b63d32fc6760] [world c30dcdb9a4] (2026-12-01T20:14:16Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge, performance) on the stop-percent diff; findings fixed: weekly-only stop with 5-hour kept at 80 (+test), native fast path defers only below 80, docstring; horizon pace documented as not applied; corrupt-meta default kept` → weekly-only stop and horizon not applied, both fixed or documented [tree 21817846b65f] (2026-12-01T21:35:51Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge, performance) on the stop-percent diff; findings fixed: weekly-only stop with 5-hour kept at 80 (+test), native fast path defers only below 80, docstring; horizon pace documented as not applied; corrupt-meta default kept` → raise needs --because and is a costly decision; corrupt meta falls back to the default 80 [tree 21817846b65f] (2026-12-01T21:35:51Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge, performance) on the stop-percent diff; findings fixed: weekly-only stop with 5-hour kept at 80 (+test), native fast path defers only below 80, docstring; horizon pace documented as not applied; corrupt-meta default kept` → 5-hour window and bounds at 95 covered by test; native mirror agrees at 80 and up [tree 21817846b65f] (2026-12-01T21:35:51Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k StopPercent` → exit 0 · reused: passed on this lane tree before (21817846b) [ran] [tree 21817846b65f497644456999b300083b5066033c] [world c30dcdb9a4] (2026-12-01T21:39:16Z)
- (ac 2) `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 101 tests in 108.5s (129 jobs, 14 at a time; slowest: Agents 18s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 11s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s; cpu 130.0 s; waited 88 s of 109 s wall for a slot (81%), 780 s summed over jobs; left free slots to others: a priority run 6 s of 109 s wall); 193 more green in the cache; joined 5 classes from a run beside this one (test_lanepilot.SweepExceptionBound, test_serve.PlanAnswerNoKeyError, test_serve.PlanGate, +2 more: 31 of this run's tests) / OK [ran] [tree 21817846b65f497644456999b300083b5066033c] [world c30dcdb9a4] (2026-12-01T21:39:16Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k StopPercent` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 1.5 s) / OK [ran] [tree 21817846b65f497644456999b300083b5066033c] [world c30dcdb9a4] (2026-12-01T21:39:17Z)
- (ac 2) `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 37 tests in 113.0s (129 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, PlanAnswerNoKeyError 6s, SessionStart 5s; cpu 75.7 s; waited 69 s of 113 s wall for a slot (61%), 798 s summed over jobs; left free slots to others: a priority run 3 s of 113 s wall); 193 more green in the cache; joined 9 classes from a run beside this one (test_fast_equiv.Agents, test_pilotsig.HeadlessEdit, test_serve.BoardRun, +6 more: 95 of this run's tests) / OK [ran] [tree 21817846b65f497644456999b300083b5066033c] [world c30dcdb9a4] (2026-12-01T21:39:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 21817846b65f] (2026-12-01T21:41:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 21817846b65f] (2026-12-01T21:41:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 21817846b65f] (2026-12-01T21:42:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eb9cfccfb0c4] (2026-12-01T21:43:16Z)
- (audit intent) `fm audit run (findings deferred to T-9687)` → ok [tree eb9cfccfb0c4] (2026-12-01T21:43:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9687)` → ok [tree eb9cfccfb0c4] (2026-12-01T21:43:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eb9cfccfb0c4] (2026-12-02T01:28:36Z)
- (audit intent) `fm audit run (findings deferred to T-9687)` → ok [tree eb9cfccfb0c4] (2026-12-02T01:28:37Z)
- (audit adversary) `fm audit run (findings deferred to T-9687)` → ok [tree eb9cfccfb0c4] (2026-12-02T01:28:38Z)
- `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 8 tests in 106.2s (8 jobs, 14 at a time; slowest: Agents 18s, SessionStart 5s, GuardCtxCost 2s; cpu 52.6 s; waited 64 s of 106 s wall for a slot (61%), 223 s summed over jobs; left free slots to others: a priority run 2 s of 106 s wall); 318 more green in the cache / OK [ran] [tree 0ebf46ca8416] [world c30dcdb9a4] (2026-12-02T01:53:00Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the stop-percent diff at round 1; finding 1 (5-hour window) decided and recorded: stays at BUDGET_STOP 80; the horizon pace-hold test fixed to share one reset (the samples compare only same-reset rows)` → finding 1 decided: the 5-hour window stays at 80 (decision recorded); the weekly stop is the only per-project setting [tree 0ebf46ca8416] (2026-12-02T01:53:00Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the stop-percent diff at round 1; finding 1 (5-hour window) decided and recorded: stays at BUDGET_STOP 80; the horizon pace-hold test fixed to share one reset (the samples compare only same-reset rows)` → a 95 stop cannot starve the interactive 5-hour window; the pace-hold test now shares one reset and passes [tree 0ebf46ca8416] (2026-12-02T01:53:00Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the stop-percent diff at round 1; finding 1 (5-hour window) decided and recorded: stays at BUDGET_STOP 80; the horizon pace-hold test fixed to share one reset (the samples compare only same-reset rows)` → 95 holds no earlier than 75 and the default holds at 70 (test_a_project_stop_moves_the_horizon_pace_hold); suites test_budget test_pilotsig test_serve 204 OK [tree 0ebf46ca8416] (2026-12-02T01:53:00Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k StopPercent` → exit 0 · Ran 1 tests in 13.5s (1 jobs, 14 at a time; slowest: Budget 0s; cpu 1.6 s; waited 10 s of 13 s wall for a slot (71%), 10 s summed over jobs) / OK [ran] [tree 0ebf46ca841632bd16ef1a59d9222db904c9ca0d] [world c30dcdb9a4] (2026-12-02T02:39:52Z)
- (ac 2) `python3 plugin/tests/run.py test_budget test_pilotsig test_serve` → exit 0 · Ran 266 tests in 358.0s (201 jobs, 14 at a time; slowest: Agents 35s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 15s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 14s; cpu 275.0 s; waited 308 s of 358 s wall for a slot (86%), 3142 s summed over jobs; left free slots to others: a priority run 4 s of 358 s wall); 60 more green in the cache / OK [ran] [tree 0ebf46ca841632bd16ef1a59d9222db904c9ca0d] [world c30dcdb9a4] (2026-12-02T02:39:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0ebf46ca8416] (2026-12-02T02:42:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0ebf46ca8416] (2026-12-02T02:42:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d38487b005d0] (2026-12-02T02:44:12Z)
- (audit intent) `fm audit run (findings deferred to T-9861)` → ok [tree d38487b005d0] (2026-12-02T02:44:21Z)
- (audit adversary) `fm audit run (findings deferred to T-9861)` → ok [tree d38487b005d0] (2026-12-02T02:44:23Z)
- (audit edge) `read the new tip's one-line diff against round 1's budget.subagent_pause change and main.rs agent_ok; reran test_fast_equiv Passthrough in the lane` → only the MIRRORS hash moved; the horizon branch round 1 changed is Python-only because sampo-fast defers when budget.json holds until; Passthrough 7/7 OK [tree 8356c2eaa888] (2026-12-02T04:43:39Z)
- (audit intent) `read the task's criteria against the lane diff (budget.py stop_percent, cli budget set --stop-percent, the native usage_stop_set deferral)` → a per-project usage stop moves the pace bounds; a stop below 80 sends the hook to Python, at or above 80 the native answer holds; the hash fix changes no behaviour [tree 8356c2eaa888] (2026-12-02T04:43:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d5e79249a)` → as recorded before the merge, after lane tip 9d5e79249a [tree d176c27e06cf] (2026-12-02T05:36:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d5e79249a)` → as recorded before the merge, after lane tip 9d5e79249a [tree d176c27e06cf] (2026-12-02T05:36:32Z)
## Log
- 2026-11-30T00:19:03Z created
- 2026-11-30T03:55:43Z set priority=urgent
- 2026-11-30T05:24:35Z planning pass: scope plugin/lib/sampo/budget.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/cli.py, plugin/defaults.json
- 2026-12-01T19:28:42Z lane: ~/.claude/foreman.lanes/T-8478 on foreman/T-8478
- 2026-12-01T19:28:47Z focused
- 2026-12-01T19:28:47Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-01T19:54:41Z done
- 2026-12-01T19:54:54Z committed cf9e9c3aaf (5 files)
- 2026-12-01T20:07:42Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T20:40:49Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-12-01T20:45:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-12-01T21:20:33Z set scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/cli.py', 'plugin/defaults.json', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-12-01T21:20:33Z scope widened: plugin/native/crates/sampo-fast/src/main.rs — the Rust mirror of budget.subagent_pause must follow the project's usage stop (test_fast_equiv MIRRORS hash), so the red-after-merge fix needs it
- 2026-12-01T21:35:46Z scope: CHANGELOG.md has the user-facing entry for this task (added in the earlier commit cf9e9c3; no further edit)
- 2026-12-01T21:36:11Z done
- 2026-12-01T21:36:22Z committed 7b3c6184ae (3 files)
- 2026-12-01T21:37:18Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:09:58Z lane pilot: reviewed at 786b0c0796d4, changes needed: waiting for the builder's next commit
- 2026-12-01T22:59:57Z lane pilot: reviewed at 786b0c0796d4, changes needed: waiting for the builder's next commit
- 2026-12-01T23:46:06Z lane pilot: reviewed at 786b0c0796d4, changes needed: waiting for the builder's next commit
- 2026-12-02T01:53:24Z done
- 2026-12-02T01:53:41Z committed 9d92155758 (1 file)
- 2026-12-02T02:33:28Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:41:22Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-9854 (session cdaa07ad)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T04:21:53Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-12-02T04:26:21Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-12-02T05:35:25Z merged foreman/T-8478 in merge train
- 2026-12-02T05:36:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T05:37:13Z done
- 2026-12-02T05:37:13Z land: close commit pending
- 2026-12-02T05:39:32Z land: close committed
- 2026-12-02T05:39:33Z lane removed: ~/.claude/foreman.lanes/T-8478
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8474 [FEATURE S, active, 2 steps] For this project, worker count is not capped at 6. Scale parallel workers up to whatever…
- T-6823 [FEATURE M, blocked, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl… — lesson: A usage limit must fail over in …
- T-3049 [FIX M, done, 3 steps] Weekly usage never leans this project: no economy mode, halved caps or paused subagents past 80% weekly — lesson: A per-project switch over…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/pilotsig.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: a per-project percent reads through stop_percent(p) at every site, never a constant
- a per-project percent must reach every mirror of the function it changes: the Rust fast path mirrors subagent_pause, and its hash test is the gate that caught it
## Files touched
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/pilotsig.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_budget.py
