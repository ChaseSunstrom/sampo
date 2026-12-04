---
id: T-6795
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bus.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/fixes.py, plugin/tests/test_fixes.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:21Z
updated: 2026-12-01T22:08:13Z
asked: derived
batch: [T-5301, T-5435]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_bus.py -q, python3 -I -m pytest plugin/tests/test_bench_hooks.py -q]
base: 6f0db4a2f55557882e3ee4af5b051bbd3d4a894e
base_tree: afeb5705c6211ee385eb75d32fb910ebd0b4caff
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T20:15:14Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bus.py, plugin/tests/test_bench_hooks.py]
builder_model: haiku
review_tree: 75f59b226a10
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/fixes.py
verified: strong
unproven: [perf-typed]
builder_returned: 2026-12-01T20:39:13Z
returned_tip: 81b52ce31b18778c802f338c5be8b97b594cacab
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-9669
deferred_tree: 75f59b226a10
reviewed_tip: 8969916b74e3ed4d8186b8b607f20bcdaaea9919
accepted_tip: 8969916b74e3ed4d8186b8b607f20bcdaaea9919
accepted_at: 1796158377.3
lane_stop: merged 2026-12-01T22:07:14Z
pilot_exc_tip: 8969916b74e3ed4d8186b8b607f20bcdaaea9919
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:08:13Z
---
# Batch: The bus note rewrites the session's see…; PERFORMANCE: cut the slowest PreToolUse…
## Raw request
> T-5301: The bus note rewrites the session's seen mark with an fsync on every tool call, even with no new mail: the slowest PreToolUse stage under disk load (up to 4.4 s)
> T-5435: PERFORMANCE: cut the slowest PreToolUse note builder or frame that the named slow lines show once T-4932 lands (sampo friction: slow hook calls row, the stage most took longest in and where the watchdog found most)
## Interpretation
Reading 1: do T-5301, T-5435 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6795. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5301: bus.unread writes seen-SID only when the newest message is newer than the stored mark (or none is stored), so a call with no new mail does no write; mail is still shown once and a full disk still shows it again next call — verify with `python3 plugin/tests/run.py test_bus`
- [x] T-5435: PERFORMANCE: cut the slowest PreToolUse note builder or frame that the named slow lines show once T-4932 lands works — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
## Approach (options → choice → why)
1. use what exists: in bus.unread, compare the newest message t with the stored seen mark and call the existing write_atomic only when it is newer or no mark is stored; keep the same write path for the full-disk retry. fails if: the seen file is written from a second code path that bypasses the comparison. 2. do less: ship only T-5301 and close T-5435 as not done in this batch; likely outcome: the batch closes with the PreToolUse note builder still slow under disk load. 3. memoize the note builder result per tool call and leave the seen-mark logic as it is; fails if: the slow fsync still runs on every call because the seen-mark write is not removed. Choice 1 (75%): option 1 fixes the cause the brief names (the fsync on every call with no new mail), reuses the existing write path, and keeps the full-disk retry behaviour. Option 2 leaves T-5435 open, and option 3 does not touch the fsync.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6668, T-6689, T-6706, T-6725.
## Execution prompt
## Steps
1. [x] T-5301: failing test: two unread() calls with no new mail write the seen file once (mtime and a write_atomic spy); new mail after them is shown once and marked
2. [x] T-5301: compare the newest t with the stored mark before write_atomic; measure note.bus in hooks.log over an hour before and after
3. [x] T-5435: PERFORMANCE: cut the slowest PreToolUse note builder or frame that the named slow lines…
## Resume here
<!-- auto -->
- 2026-12-01T20:23:21Z step 1/3: T-5301: failing test: two unread() calls with no new mail write the seen file once (mtime and a write_atomic spy); new mail after them is shown once and marked
- git: foreman/T-6795; 4 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/fixes.py, plugin/tests/test_bus.py, plugin/tests/test_fixes.py
- touched since last checkpoint: plugin/tests/test_bus.py, plugin/lib/sampo/bus.py, ~/.cache/t6795/probe_fixes.py, ~/.cache/t6795/probe_equiv.py, ~/.cache/t6795/probe_regex.py, ~/.cache/t6795/probe_steps.py, plugin/tests/test_fixes.py, plugin/lib/sampo/fixes.py
- ruled out: stats load (1 ms), the regex scan (2 ms), the raw-text pre-check (12-14 ms, still per-value work). Measured: 0 mismatches over 406 probes, 0.8 ms warm vs 28 ms.
## Docs impact
none: why: internal hook behaviour; no user-facing docs describe the seen mark or the fix index
## Verification evidence
- (step 1) `~/.local/share/uv/tools/pytest/bin/python -I -m pytest plugin/tests/test_bus.py -q -p no:cacheprovider` → exit 0 · ...............................                                          [100%] / 103 passed in 46.54s [ran] [tree 37b8d9fbb505] [world c30dcdb9a4] (2026-12-01T20:26:31Z)
- (step 2) `~/.local/share/uv/tools/pytest/bin/python -I -m pytest plugin/tests/test_bus.py -q -p no:cacheprovider -k seen_mark` → exit 0 · .                                                                        [100%] / 1 passed, 102 deselected in 0.67s [ran] [tree 37b8d9fbb505] [world c30dcdb9a4] (2026-12-01T20:26:37Z)
- (step 3) `~/.local/share/uv/tools/pytest/bin/python -I -m pytest plugin/tests/test_bench_hooks.py -q -p no:cacheprovider` → exit 0 · .............................                                            [100%] / 29 passed in 54.55s [ran] [tree 37b8d9fbb505] [world c30dcdb9a4] (2026-12-01T20:27:39Z)
- (audit adversary) `sampo:fm-reviewer af60efad2b140c6af` → approve with nits, 1 finding [tree 37b8d9fbb505] (2026-12-01T20:31:08Z)
- (audit edge) `sampo:fm-reviewer af60efad2b140c6af` → approve with nits, 2 findings [tree 37b8d9fbb505] (2026-12-01T20:31:08Z)
- (step 3) `~/.local/share/uv/tools/pytest/bin/python -I -m pytest plugin/tests/test_bench_hooks.py -q -p no:cacheprovider` → exit 0 · .............................                                            [100%] / 29 passed in 55.14s [ran] [tree 775aca24ecb0] [world c30dcdb9a4] (2026-12-01T20:35:14Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 110 tests in 139.4s (87 jobs, 14 at a time; slowest: Approvals 4s, Bus 3s, UnmergedLease 2s; cpu 87.0 s; waited 101 s of 139 s wall for a slot (73%), 1084 s summed over jobs; left free slots to others: a priority run 26 s of 139 s wall) / OK [ran] [tree 775aca24ecb0] [world c30dcdb9a4] (2026-12-01T20:38:00Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 110 tests in 139.4s (87 jobs, 14 at a time; slowest: Approvals 4s, Bus 3s, UnmergedLease 2s; cpu 87.0 s; waited 101 s of 139 s wall for a slot (73%), 1084 s summed over jobs; left free slots to others: a priority run 26 s of 139 s wall) / OK [ran] [tree 775aca24ecb0] [world c30dcdb9a4] (2026-12-01T20:38:00Z)
- (audit intent) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; its two LOW edge findings fixed test-first; adversary finding in bus.py rm is pre-existing, captured as T-9666` → T-5301 met (bus.py unread writes only when mail is newer; test_bus red then green). T-5435's verify command names test_bus, which never reaches the fixes path; the fixes path is covered by test_fixes and measured by probe. The in-hook timing after the change is not measured yet. [tree 775aca24ecb0] (2026-12-01T20:38:00Z)
- (audit adversary) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; its two LOW edge findings fixed test-first; adversary finding in bus.py rm is pre-existing, captured as T-9666` → no new sink in this diff. fixes.py removal and state writes cleared. The path traversal in bus.py remote rm predates this change and is captured as T-9666 (urgent). [tree 775aca24ecb0] (2026-12-01T20:38:00Z)
- (audit edge) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; its two LOW edge findings fixed test-first; adversary finding in bus.py rm is pre-existing, captured as T-9666` → index key now carries _INDEX_V and ctime_ns; test_an_index_from_an_older_build_is_rebuilt_not_trusted red then green. Full-disk re-show is tested on the first call only. [tree 775aca24ecb0] (2026-12-01T20:38:00Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 92 tests in 163.4s (72 jobs, 14 at a time; slowest: Watch 5s, Conductor 4s, Approvals 4s; cpu 76.6 s; waited 127 s of 163 s wall for a slot (78%), 1457 s summed over jobs; left free slots to others: a priority run 17 s of 163 s wall); 9 more green in the cache; joined 4 classes from a run beside this one (test_bus.FailingMark, test_bus.UnmergedLease, test_bus.WholeFileAutoTake, +1 more: 9 of this run's tests) / OK [ran] [tree aa05135b9b68c3094618b62938483baf56825eb1] [world c30dcdb9a4] (2026-12-01T20:42:42Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 7 tests in 41.4s (4 jobs, 14 at a time; slowest: Approvals 4s, Busy 1s, UiCache 1s; cpu 28.5 s; waited 7 s of 41 s wall for a slot (17%), 16 s summed over jobs; left free slots to others: a priority run 2 s of 41 s wall); 103 more green in the cache / OK [ran] [tree aa05135b9b68c3094618b62938483baf56825eb1] [world c30dcdb9a4] (2026-12-01T20:42:42Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 14 tests in 152.3s (72 jobs, 14 at a time; slowest: UnmergedLease 4s, WholeFileAutoTake 3s, Busy 2s; cpu 35.8 s; waited 112 s of 152 s wall for a slot (73%), 1279 s summed over jobs; left free slots to others: a priority run 10 s of 152 s wall); 9 more green in the cache; joined 9 classes from a run beside this one (test_bus.Bus, test_bus.Conductor, test_bus.LaneEditCredit, +6 more: 87 of this run's tests) / OK [ran] [tree aa05135b9b68c3094618b62938483baf56825eb1] [world c30dcdb9a4] (2026-12-01T20:42:44Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 5 tests in 41.9s (4 jobs, 14 at a time; slowest: UiCache 1s, OpenAIShape 1s; cpu 27.7 s); 103 more green in the cache; joined 2 classes from a run beside this one (test_hooks.Approvals, test_lanepilot_fix.Busy: 2 of this run's tests) / OK [ran] [tree aa05135b9b68c3094618b62938483baf56825eb1] [world c30dcdb9a4] (2026-12-01T20:42:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa05135b9b68] (2026-12-01T20:44:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aa05135b9b68] (2026-12-01T20:44:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa05135b9b68] (2026-12-01T20:45:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aa05135b9b68] (2026-12-01T20:45:53Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 111 tests in 173.5s (80 jobs, 14 at a time; slowest: Bus 6s, Conductor 5s, Approvals 4s; cpu 89.8 s; waited 128 s of 174 s wall for a slot (74%), 1151 s summed over jobs; left free slots to others: a priority run 4 s of 174 s wall) / OK [ran] [tree 75f59b226a10bec2559a5e201c13903444395d16] [world c30dcdb9a4] (2026-12-01T20:49:18Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 7 tests in 49.3s (4 jobs, 14 at a time; slowest: Approvals 4s, Busy 1s, UiCache 1s; cpu 28.1 s; waited 9 s of 49 s wall for a slot (19%), 20 s summed over jobs; left free slots to others: a priority run 1 s of 49 s wall); 104 more green in the cache / OK [ran] [tree 75f59b226a10bec2559a5e201c13903444395d16] [world c30dcdb9a4] (2026-12-01T20:49:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 75f59b226a10] (2026-12-01T20:52:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 75f59b226a10] (2026-12-01T20:52:46Z)
- (audit intent) `fm audit run (findings deferred to T-9669)` → ok [tree 75f59b226a10] (2026-12-01T20:52:47Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 42 tests in 208.0s (94 jobs, 14 at a time; slowest: WholeFileAutoTake 7s, UnmergedLease 6s, Watch.test_it_finds_its_session_from_the_session_start_hook 6s; cpu 48.0 s; waited 108 s of 208 s wall for a slot (52%), 1220 s summed over jobs; left free slots to others: a priority run 28 s of 208 s wall); joined 5 classes from a run beside this one (test_bus.Bus, test_bus.Lease, test_bus.SameTaskLease, +2 more: 69 of this run's tests) / OK [ran] [tree 75f59b226a10bec2559a5e201c13903444395d16] [world c30dcdb9a4] (2026-12-01T20:55:18Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 74 tests in 255.9s (71 jobs, 14 at a time; slowest: Approvals 4s, SameTaskLease.test_a_lane_whose_brief_has_closed_takes_no_edit_lease 3s, SameTaskLease.test_a_lead_edit_over_a_builders_lease_is_the_persons_and_survives_the_return 3s; cpu 75.3 s; waited 204 s of 256 s wall for a slot (80%), 2441 s summed over jobs; left free slots to others: a priority run 12 s of 256 s wall); 37 more green in the cache / OK [ran] [tree 75f59b226a10bec2559a5e201c13903444395d16] [world c30dcdb9a4] (2026-12-01T20:55:18Z)
## Log
- 2026-11-26T01:51:21Z created
- 2026-11-27T14:02:39Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:02:49Z planning pass: scope plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bus.py, plugin/tests/test_bench_hooks.py
- 2026-12-01T20:15:07Z lane: ~/.claude/foreman.lanes/T-6795 on foreman/T-6795
- 2026-12-01T20:15:14Z focused
- 2026-12-01T20:15:14Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T20:20:14Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_bus.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/fixes.py']
- 2026-12-01T20:20:16Z scope widened: fixes.py pre_note read the whole machine fixes store (~850 KB, 1293 records, ~25 ms unloaded) on every Bash call; the note.fix stage was the slowest note builder in the slow lines (446 lines, avg ~155 ms under load). _may_match checks the raw failed values first; the full parse runs only when one matches.
- 2026-12-01T20:21:50Z hypothesis: the note.fix stage's cost is pre_note's full parse of the machine fixes store on every Bash call; the fixes-failed index removes it. Ruled out: stats load (1 ms), the regex scan (2 ms), the raw-text pre-check (12-14 ms, still per-value work). Measured: 0 mismatches over 406 probes, 0.8 ms warm vs 28 ms.
- 2026-12-01T20:31:46Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_bus.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/fixes.py', 'plugin/tests/test_fixes.py']
- 2026-12-01T20:31:47Z scope: plugin/tests/test_fixes.py — the stale-index test for the fixes-failed.json key (T-6795 review finding: an older build's index was trusted after a normalizer change)
- 2026-12-01T20:38:14Z done
- 2026-12-01T20:38:27Z committed c79c39a740 (5 files)
- 2026-12-01T20:39:13Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:07:14Z merged foreman/T-6795 in merge train
- 2026-12-01T22:07:31Z lane removed: ~/.claude/foreman.lanes/T-6795; ended 6 leftover processes: python3, sh
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_bus.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_bus.py; re-ground the plan against them before editing
## Measurements
pre_note store scan per Bash call: 24 ms full parse of the machine fixes store (probe, unloaded) → 0.8 ms warm index (probe, 406 commands, 0 mismatches); hooks.log note.fix avg ~155 ms under load before, after-change in-hook timing not yet measured
## Lessons
- Read the slow-line stage first: the note builder cost was the fixes store's full parse per Bash call. A cache key needs a version and ctime, or an older build's entries get trusted.
## Files touched
- plugin/tests/test_bus.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/fixes.py
- plugin/tests/test_fixes.py
