---
id: T-6839
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/spawn.py, plugin/tests/test_child_launch.py, plugin/agents/fm-resolver.md, plugin/lib/sampo/pilotsig.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:46Z
updated: 2026-11-30T03:59:50Z
asked: derived
batch: [T-6070, T-6319]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_child_launch.py -q, python3 -m pytest plugin/tests/test_child_launch.py plugin/tests/test_fleet_focus.py -q, python3 -m pytest plugin/tests/test_agents.py -q]
lane_branch: foreman/T-6839
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T01:14:34Z
plan0_scope: [plugin/lib/sampo/spawn.py, plugin/tests/test_child_launch.py, plugin/agents/fm-resolver.md]
builder_model: haiku
review_tree: 3b32c9d91d6b
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/pilotsig.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:12:19Z
returned_tip: 8c03706174f2d090863220272d75e7723e3ec165
pilot_tip: 8c03706174f2d090863220272d75e7723e3ec165
pilot_inputs: ac24addbf68f5539f2e3715070993ca6996aac3de5a1283ece2db15b48407c71
pilot_code: f763ae50c11c
pilot_ok: [adversary:8c03706174f2d090863220272d75e7723e3ec165, edge:8c03706174f2d090863220272d75e7723e3ec165]
pilot_escalated: 1 fix round made no commit: intent
pilot_reason: reviewed at 8c03706174f2, changes needed: waiting for the builder's next commit
pilot_for: 2026-11-30T02:12:19Z
pilot_done_at: 2026-11-30T03:36:52Z
pilot_exc_tip: 8c03706174f2d090863220272d75e7723e3ec165
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:52Z
pilot_done_for: 2026-11-30T02:12:19Z
pilot_done_tip: 8c03706174f2d090863220272d75e7723e3ec165
pilot_outcome: exception
---
# Batch: T-6014 follow-up: a resolver try that d…; Trunk red after T-6014: test_child_laun…
## Raw request
> T-6070: T-6014 follow-up: a resolver try that dirties the lane after moving it releases silently with no lead line, because pilotsig's plan returns None; give it a cause and a line
> T-6319: Trunk red after T-6014: test_child_launch ALLOWED lists pilotsig.py::_stuck but not pilotsig.py::words (two failures), and test_lanepilot_trigger test_Resolve_give_up_names_the_conflict_shape_where_it_is_known fails 'none' != 'failed'
> (a follow-up captured on T-5840)
## Interpretation
Reading 1: do T-6070, T-6319 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6839. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6070: T-6014 follow-up: a resolver try that dirties the lane after moving it releases silently… works — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty`
- [x] T-6319: Trunk red after T-6014: test_child_launch ALLOWED lists pilotsig.py::_stuck but not… works — verify with `python3 plugin/tests/run.py test_child_launch -k test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason && python3 plugin/tests/run.py test_lanepilot_trigger -k test_Resolve_give_up_names_the_conflict_shape_where_it_is_known`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix the resolver path that T-6014 changed so pilotsig's plan returns a cause and a line, and make the give-up result 'failed' where a shape is known; fails if: pilotsig's plan returns None on a path the fix does not cover. 2) do less: change only the test_Resolve_give_up expectation from 'none' to 'failed' and leave the silent release; likely outcome: the test passes but the lane still releases with no line. 3) revert T-6014 entirely; likely outcome: it reintroduces what T-6014 fixed and the ALLOWED list problem becomes moot only by losing the fix. Choice 1 (60%): both failures come from T-6014's changes, so fixing there keeps its behavior while adding the missing cause and line.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_spawn.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, docs/map/files-lib-8.md, plugin/tests/test_lanepilot_fix.py; past FIXes T-6570.
## Execution prompt
## Steps
1. [x] T-6070: T-6014 follow-up: a resolver try that dirties the lane after moving it releases silently…
2. [x] T-6319: Trunk red after T-6014: test_child_launch ALLOWED lists pilotsig.py::_stuck but not…
## Resume here
<!-- auto -->
- 2026-11-30T01:46:14Z steps 2/2 done
- git: foreman/T-6839; 2 uncommitted: plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py
- touched since last checkpoint: plugin/lib/sampo/pilotsig.py
## Docs impact
none: no doc describes the resolver give-up line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 1.4 s) / OK [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:18:43Z)
- (step 2) `python3 plugin/tests/run.py test_child_launch -k test_every_launch` → exit 0 · Ran 1 tests in 25.5s (1 jobs, 7 at a time; slowest: LaunchSites 21s; cpu 9.5 s) / OK [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:24:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k give_up_names_the_conflict_shape_where_it_is_known` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 7 at a time; slowest: LanePilot 4s; cpu 2.1 s) / OK [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:24:15Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 95 tests in 221.9s (79 jobs, 7 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 2s; cpu 45.7 s; waited 199 s of 222 s wall for a slot (90%), 1317 s summed over jobs) / OK [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:40:04Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → ✗ exit 1 · Ran 1 tests in 10.0s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 6.5 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) (start tree + this task's tests) [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:40:42Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 1.4 s) / OK [ran] [tree dccde65646e5] [world c30dcdb9a4] (2026-11-30T01:40:42Z)
- (audit intent) `sampo:fm-reviewer a548b60fddbe35b9d` → approve with nits, 0 findings [tree dccde65646e5] (2026-11-30T01:43:07Z)
- (audit adversary) `sampo:fm-reviewer a548b60fddbe35b9d` → approve with nits, 0 findings [tree dccde65646e5] (2026-11-30T01:43:07Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 6.4 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) (start tree + this task's tests) [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:46:05Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 7 at a time; slowest: LanePilot 0s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (75%), 6 s summed over jobs) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:46:05Z)
- (audit intent) `Read T-6070 and T-6319 against the diff: the head-moved case now gives a failed outcome with one lead line; T-6319's ALLOWED entry was already present` → clean: both criteria map to the changed code and tests [tree e4aae706d0c9] (2026-11-30T01:46:49Z)
- (audit adversary) `Reviewer pass on the diff: kill paths unchanged, pid-kill sites in pilotsig.py still go through killsafe` → clean: no new kill or spawn path [tree e4aae706d0c9] (2026-11-30T01:46:50Z)
- (audit edge) `Reviewer pass: one LOW finding, a no-commit try on a settled lane could get a false waits-for-a-person line` → fixed: the line needs a moved head and an unsettled task (not settled(p, b)); test_lanepilot_trigger 95 OK [tree e4aae706d0c9] (2026-11-30T01:46:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 7 at a time; slowest: LanePilot 0s; cpu 1.3 s) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:46:55Z)
- (step 2) `python3 plugin/tests/run.py test_child_launch -k test_every_launch` → exit 0 · Ran 1 tests in 12.0s (1 jobs, 7 at a time; slowest: LaunchSites 10s; cpu 8.8 s) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:47:09Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty_commit_gives_up` → ✗ exit 1 · Ran 1 tests in 7.6s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 5.9 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) (start tree + this task's tests) [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:47:33Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty_commit_gives_up` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 1.4 s) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:47:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:46:55Z [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:47:57Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch -k ALLOWED && python3 plugin/tests/run.py test_lanepilot_trigger -k give_up_names_the_conflict_shape_where_it_is_known` → ✗ exit 1 · run.py: no test matches test_child_launch with -k ALLOWED; did you mean -k test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason? [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:47:57Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k test_Resolve_give_up_names_the_conflict_shape_where_it_is_known` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 1.9 s) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:48:11Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch -k test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason && python3 plugin/tests/run.py test_lanepilot_trigger -k test_Resolve_give_up_names_the_conflict_shape_where_it_is_known` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 7 at a time; slowest: LanePilot 1s; cpu 1.9 s) / OK [ran] [tree e4aae706d0c9] [world c30dcdb9a4] (2026-11-30T01:48:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolver_dirty` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 1.5 s) / OK [ran] [tree 3b32c9d91d6b64c94cc259aa09bf441a9e232347] [world c30dcdb9a4] (2026-11-30T02:12:36Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch -k test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason && python3 plugin/tests/run.py test_lanepilot_trigger -k test_Resolve_give_up_names_the_conflict_shape_where_it_is_known` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 2.0 s) / OK [ran] [tree 3b32c9d91d6b64c94cc259aa09bf441a9e232347] [world c30dcdb9a4] (2026-11-30T02:12:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3b32c9d91d6b] (2026-11-30T02:13:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3b32c9d91d6b] (2026-11-30T02:13:54Z)
## Log
- 2026-11-26T01:51:46Z created
- 2026-11-27T14:12:22Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:12:33Z planning pass: scope plugin/lib/sampo/spawn.py, plugin/tests/test_child_launch.py, plugin/agents/fm-resolver.md
- 2026-11-30T01:14:30Z lane: ~/.claude/foreman.lanes/T-6839 on foreman/T-6839
- 2026-11-30T01:14:34Z focused
- 2026-11-30T01:14:34Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T01:18:33Z set scope=['plugin/lib/sampo/spawn.py', 'plugin/tests/test_child_launch.py', 'plugin/agents/fm-resolver.md', 'plugin/lib/sampo/pilotsig.py']
- 2026-11-30T01:18:36Z scope: pilotsig.py added: T-6070's fix is in _resolve_run (the dirty-tree try's line); the brief's scope listed spawn.py, which the plan read did not need
- 2026-11-30T01:48:04Z criterion 2 verify: `python3 plugin/tests/run.py test_child_launch -k ALLOWED && python3 plugin/tests/run.py test_lanepilot_trigger -k give_up_names_the_conflict_shape_where_it_is_known` → `python3 plugin/tests/run.py test_child_launch -k test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason && python3 plugin/tests/run.py test_lanepilot_trigger -k test_Resolve_give_up_names_the_conflict_shape_where_it_is_known`
- 2026-11-30T01:48:05Z brief defect: criterion 2's verify used -k ALLOWED, which matches no test; corrected to the real test names (test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason and test_Resolve_give_up_names_the_conflict_shape_where_it_is_known)
- 2026-11-30T01:48:51Z done
- 2026-11-30T01:49:03Z committed f7d9b799d7 (3 files)
- 2026-11-30T02:12:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T02:32:43Z lane pilot: reviewed at 8c03706174f2, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:53Z lane pilot: reviewed at 8c03706174f2, changes needed: waiting for the builder's next commit
- 2026-11-30T03:59:50Z lane removed: ~/.claude/foreman.lanes/T-6839 (branch foreman/T-6839 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/agents/fm-resolver.md, plugin/lib/sampo/spawn.py, plugin/tests/test_child_launch.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lanepilot_trigger resolver_dirty_commit_gives_up (new): fails on the base tree with no line
## Lessons
- a resolver try that moves the lane off its park can dirty it and release with no line: check the head moved, not the plan's cause class
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/pilotsig.py
