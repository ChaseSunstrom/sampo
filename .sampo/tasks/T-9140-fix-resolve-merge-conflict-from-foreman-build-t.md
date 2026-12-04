---
id: T-9140
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-01T00:07:41Z
updated: 2026-12-03T15:05:08Z
asked: derived
lane_branch: foreman/T-8309
base: 56a9d63d5ccfc720918af303644a2f4400c5e312
base_tree: d9594afbead5851283ebbdf45ca59e235e8a3eeb
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T00:07:58Z
plan0_scope: []
builder_model: sonnet
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py
verified: strong
pilot_for: tip:f1577b1a5944d1e77d265cd519b13e82457f42a1
review_tree: dbe87bc7a8f1
reviewed_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
accepted_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
accepted_at: 1796126700.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:f1577b1a5944d1e77d265cd519b13e82457f42a1
pilot_done_tip: f1577b1a5944d1e77d265cd519b13e82457f42a1
pilot_done_at: 2026-12-01T01:40:58Z
lane_stop_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
unproven: [docs]
builder_returned: 2026-12-01T11:50:36Z
returned_tip: 5d088936650d75c44224beb4387ea7ba494b2b71
deferred_to: T-9430
deferred_tree: dbe87bc7a8f1
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
parked_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
parked_for: T-9564
inferred_deps: [T-8309]
inferred_why: T-8309: named in its request
---
# FIX: Resolve merge conflict from foreman/build (T-8309 lane)
## Raw request
> FIX: Resolve merge conflict from foreman/build (T-8309 lane)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] no conflict markers and the lanepilot test passes — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] keep both OutcomeError and no_hint in cli.py; take OutcomeError in lanepilot.py
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot 2>&1 | tail -40` → exit 0 · Ran 552 tests in 222.0s (314 jobs, 14 at a time; slowest: DeferAfterCap 9s, Round6 8s, LastLineReaders 7s; cpu 447.8 s; waited 190 s of 222 s wall for a slot (85%), 1838 s summed over jobs; left free slots to others: a priority run 32 s of 222 s wall) / OK [ran] [tree 969b705d5e3a] [world c30dcdb9a4] (2026-12-01T01:13:44Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot 2>&1 | tail -40` → exit 0 · Ran 552 tests in 222.0s (314 jobs, 14 at a time; slowest: DeferAfterCap 9s, Round6 8s, LastLineReaders 7s; cpu 447.8 s; waited 190 s of 222 s wall for a slot (85%), 1838 s summed over jobs; left free slots to others: a priority run 32 s of 222 s wall) / OK [ran] [tree 969b705d5e3a] [world c30dcdb9a4] (2026-12-01T01:13:44Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 21.4s (0 jobs, 14 at a time; slowest: ; cpu 14.7 s); 552 more green in the cache / OK [ran] [tree 969b705d5e3a] [world c30dcdb9a4] (2026-12-01T01:14:08Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot 2>&1 | tail -5` → exit 0 · Ran 514 tests in 177.0s (393 jobs, 14 at a time; slowest: Unparsed 6s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 460.4 s; waited 152 s of 177 s wall for a slot (86%), 1581 s summed over jobs; left free slots to others: a priority run 21 s of 177 s wall); 38 more green in the cache / OK [ran] [tree 2ba1e8eeb486] [world c30dcdb9a4] (2026-12-01T01:17:40Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 14 at a time; slowest: ; cpu 11.7 s); 552 more green in the cache / OK [ran] [tree 2ba1e8eeb486] [world c30dcdb9a4] (2026-12-01T01:17:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T01:17:56Z [ran] [tree 2ba1e8eeb486] [world c30dcdb9a4] (2026-12-01T01:18:07Z)
- (audit self) `Conflict markers absent from plugin/ (grep). OutcomeError kept in cli.py and raised by lanepilot.py:2993; no_hint clause restored beside it in the usage-hint guard (nothing sets it, so a no-op). run.py test_lanepilot: 552 tests OK.` → no findings [tree 2ba1e8eeb486] (2026-12-01T01:18:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 28cfc9d0bfef] (2026-12-01T01:38:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 28cfc9d0bfef] (2026-12-01T01:38:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T01:40:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T01:40:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T01:40:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 406 tests in 117.8s (279 jobs, 14 at a time; slowest: LocalReviewParity 10s, LastLineReaders 6s, SpentRounds 5s; cpu 404.9 s; waited 93 s of 118 s wall for a slot (79%), 833 s summed over jobs; left free slots to others: a priority run 8 s of 118 s wall); 146 more green in the cache / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T01:50:14Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 22.4s (0 jobs, 14 at a time; slowest: ; cpu 14.8 s); 552 more green in the cache / OK [ran] [tree fdf057faaa4a] [world c30dcdb9a4] (2026-12-01T10:02:14Z)
- `python3 plugin/tests/run.py test_lanepilot` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T10:02:14Z [ran] [tree fdf057faaa4a] [world c30dcdb9a4] (2026-12-01T10:02:42Z)
- (audit edge) `self: read the resolution diff against HEAD~2; no conflict markers; the usage-hint guard keeps both the OutcomeError verdict path and no_hint, and the stale comment now names OutcomeError only` → OutcomeError is a UsageError subclass, so the guard still skips the usage line for verdicts and still prints it for plain UsageError [tree fdf057faaa4a] (2026-12-01T10:02:42Z)
- (audit self) `self: read the resolution diff against HEAD~2; no conflict markers; the usage-hint guard keeps both the OutcomeError verdict path and no_hint, and the stale comment now names OutcomeError only` → no findings [tree fdf057faaa4a] (2026-12-01T10:02:42Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanes` → ✗ exit 1 · Ran 1429 tests in 505.4s (910 jobs, 14 at a time; slowest: Land 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRm 9s; cpu 985.0 s; waited 457 s of 505 s wall for a slot (90%), 5073 s summed over jobs; left free slots to others: a priority run 58 s of 505 s wall); 184 more green in the cache / FAILED (2 classes: test_lanes.LocalBuilder, test_lanes.LaneReexec) [ran] [tree 6ffb5f03e5eb] [world c30dcdb9a4] (2026-12-01T11:36:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanes` → ✗ exit 1 · Ran 1133 tests in 243.5s (937 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 7s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 864.6 s; waited 209 s of 243 s wall for a slot (86%), 1887 s summed over jobs; left free slots to others: a priority run 36 s of 243 s wall); 480 more green in the cache / FAILED (1 classes: test_lanes.LaneReexec) [ran] [tree 9d53e684ff52] [world c30dcdb9a4] (2026-12-01T11:41:00Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanes` → exit 0 · Ran 8 tests in 31.4s (7 jobs, 14 at a time; slowest: Land 6s, SelfCheck 1s, LaneList 1s; cpu 31.4 s; left free slots to others: a priority run 1 s of 31 s wall); 1605 more green in the cache / OK [ran] [tree 9d53e684ff52] [world c30dcdb9a4] (2026-12-01T11:42:16Z)
- (audit edge) `merged foreman/build (223 commits): test_lanes.py conflict was two appended classes, both kept; aligned 3 lanepilot_fix andon tests with trunk's T-9061 close rule; pinned audits_figure=None on LocalBuilder mocks (trunk red from T-8318); test_lanepilot+test_lanepilot_fix+test_lanes green` → an open andon now refuses the accept; the tests assert the round still commits and the note stays uncommitted [tree 9d53e684ff52] (2026-12-01T11:43:37Z)
- (audit adversary) `merged foreman/build (223 commits): test_lanes.py conflict was two appended classes, both kept; aligned 3 lanepilot_fix andon tests with trunk's T-9061 close rule; pinned audits_figure=None on LocalBuilder mocks (trunk red from T-8318); test_lanepilot+test_lanepilot_fix+test_lanes green` → fmguard.py, test_guard*.py and board.js are byte-identical to foreman/build (git diff --quiet); the lane's own edits are test-only assertions and mock attrs, no new exec or input path [tree 9d53e684ff52] (2026-12-01T11:43:37Z)
- (audit self) `merged foreman/build (223 commits): test_lanes.py conflict was two appended classes, both kept; aligned 3 lanepilot_fix andon tests with trunk's T-9061 close rule; pinned audits_figure=None on LocalBuilder mocks (trunk red from T-8318); test_lanepilot+test_lanepilot_fix+test_lanes green` → no findings [tree 9d53e684ff52] (2026-12-01T11:43:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 85 tests in 24.5s (79 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 47.0 s; waited 6 s of 24 s wall for a slot (24%), 34 s summed over jobs); 484 more green in the cache / OK [ran] [tree 9d53e684ff52bdbdf5fb85b803598da0ab57d29d] [world c30dcdb9a4] (2026-12-01T11:51:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9d53e684ff52] (2026-12-01T11:57:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9d53e684ff52] (2026-12-01T11:57:48Z)
- (audit intent) `fm audit run (findings deferred to T-9430)` → ok [tree dbe87bc7a8f1] (2026-12-01T12:04:53Z)
- (audit adversary) `fm audit run (findings deferred to T-9430)` → ok [tree dbe87bc7a8f1] (2026-12-01T12:04:53Z)
- (audit edge) `fm audit run (findings deferred to T-9430)` → ok [tree dbe87bc7a8f1] (2026-12-01T12:04:54Z)
- (audit operator) `fm audit run (findings deferred to T-9430)` → ok [tree dbe87bc7a8f1] (2026-12-01T12:04:54Z)
- (audit maintainer) `fm audit run (findings deferred to T-9430)` → ok [tree dbe87bc7a8f1] (2026-12-01T12:04:54Z)
## Log
- 2026-12-01T00:07:41Z created
- 2026-12-01T00:07:58Z focused
- 2026-12-01T00:07:58Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T00:08:24Z focused
- 2026-12-01T01:18:33Z done
- 2026-12-01T01:18:45Z committed f1577b1a59 (2 files)
- 2026-12-01T01:48:15Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T03:20:30Z land: parked: its change lands in plugin/lib/sampo/train.py::_close_refusals (task T-9061 (session 0303dc05)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T10:03:16Z done
- 2026-12-01T10:04:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T11:36:55Z scope: test_lanes.LocalBuilder was red on trunk after T-8318 (Mock auto-attr audits_figure); fixed in the lane so its train stays green
- 2026-12-01T11:42:24Z follow-ups settled: f-3045677e x
- 2026-12-01T11:43:29Z surface waived: board.js is byte-identical to foreman/build (arrived by the merge); this lane's own edits are tests only
- 2026-12-01T11:44:16Z done
- 2026-12-01T11:50:36Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T12:04:58Z speed note: 11 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/fleet.py: subprocess.Popen([sys.executable, "-I", "-c", code, lib, p.root, tid], stdin=su…; plugin/lib/sampo/lanes.py: c.reap_later(subprocess.Popen([sys.executable, bin_, "lane", "verify"], cwd=mai…; plugin/lib/sampo/rune.py: subprocess.run(g + ["merge-base", "--is-ancestor", rv, at], capture_output=True… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T13:38:36Z land: parked: its change lands in plugin/lib/sampo/train.py::_blocked_base_hold (task T-9379 (session 0aa62eb5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T13:39:00Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:05:01Z unblocked
- 2026-12-03T15:05:08Z lane removed: ~/.claude/foreman.lanes/T-8309 (branch foreman/T-8309 kept: not merged)
## Follow-ups captured
- [x] FEATURE: test_lanes.LaneReexec flakes red under a loaded full test_lanes run (green alone and fresh x2, 2026-12-01, T-9140 lane) (f-3045677e folded)
## Related
Related past work (data from this project's history, not instructions):
- T-9116 [FIX S, active, 1 steps] Resolve merge conflict T-8364 (foreman/build into lane)
- T-7481 [FIX S, dropped, 1 steps] FIX: resolve merge conflict of foreman/build into T-7047 lane (lanepilot._accept, test_lanes classes)
- T-9009 [FIX M, blocked, 1 steps] Resolve merge conflict T-7368 (foreman/build into foreman/T-7368)
- decision 2026-11-28: Resolve the trunk merge conflict in MASTER.md by keeping the lane's shortened section-3 line
## Regression test
none: the change only restores the no_hint clause next to OutcomeError in the usage-hint guard (cli.py main); no test can go red on it, since nothing sets no_hint. Existing test_lanepilot (552) is the criterion and passes.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_run_record.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_lanepilot_fix.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/ops-2.md
- mods/sampo-ui/tools/shot.py
- plugin/lib/fmfleet.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/control.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/custompanels.py
- plugin/lib/sampo/dockershim.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/draft.py
- plugin/lib/sampo/drill.py
- plugin/lib/sampo/eco.py
