---
id: T-5758
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py]
depends_on: []
source: discovered
created: 2026-11-22T08:14:58Z
updated: 2026-12-03T05:37:04Z
lane_branch: foreman/T-5758
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:33:40Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T09:33:51Z
plan0_scope: [plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py]
builder_model: haiku
review_tree: c303ab41ac72
changes_asked: a6c8a9aa2e6143b7c
changes_asked_at: 2026-12-02T10:40:04Z
changes_asked_tree: c303ab41ac72
run_kept: ~/.claude/foreman.lanes/T-5758
resume_model: sonnet
builder: 2026-12-03T05:37:04Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# A dead local model profile costs every short-lived sampo call a ~2 s re-probe, because…
## Raw request
> PERF: a dead local model profile costs every short-lived sampo call a ~2 s re-probe, because moonscale._down is per process. Share the down mark in a small backoff file (profile, until) that every caller reads, so one failed probe spares all callers until it expires (seen by T-5723's builder).
## Interpretation
- Reading 1 (chosen): the down mark for a failed local model profile must be shared across processes. moonscale._down (moonscale.py:642, set at 724) is an in-process dict, so every short-lived sampo call re-probes the dead server and waits about 2 s again. Store {profile: until} in a small backoff file under state_dir(), read by every caller before a probe. - Reading 2 (ruled out): the 2 s cost is a timeout problem and the fix is a shorter probe timeout. Ruled out: a short timeout still re-probes on every call, which is the reported cost.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a profile marked down by one process is skipped by a fresh process until DOWN_S passes — verify with `python3 plugin/tests/run.py test_moons_scale`
- [ ] a corrupt or unreadable backoff file falls back to the in-process mark and does not raise — verify with `python3 plugin/tests/run.py test_moons_scale`
- [ ] the retry path after a wait still probes the server again (_down cleared, file cleared) — verify with `python3 plugin/tests/run.py test_moons_scale`
## Non-goals
## Approach (options → choice → why)
1) Option A (chosen, 75%): JSON file under state_dir() (moons-down.json), written atomically (temp file + os.replace) under the existing _lock. _is_down(name) and _mark_down(name, until) read and write the file; any OSError or ValueError falls back to the in-process dict so a broken state dir never blocks a call. Likely outcome: the first failed probe in a 600 s window costs one wait and every later process skips the profile. Clear the file where _down.clear() runs (moonscale.py:1164) so the wait-and-retry path still re-asks the server. 2) Option B: a shared sqlite row. Likely outcome: the same cross-process mark. Fails if: the new dependency and its locking misbehave for one key. Rejected: a new dependency and locking for one key. 3) Option C: keep the dict and lower DOWN_S. Likely outcome: a shorter window. Fails if: every new process still re-probes inside the window, which is the reported cost. Rejected: it does not remove the cross-process re-probe. 4) use-what-exists: state_dir() (core.py:636) and the atomic-write helper other state files already use, so no new store. Likely outcome: the file reuses the existing write path. Fails if: that helper does not accept a path outside the state layout. 5) do-less: lower DOWN_S only. Likely outcome: fewer waits per window. Fails if: each process still pays one probe per window. Rejected as the sole fix. Choice A (75%): it removes the cross-process re-probe with the state dir and write path the repo already has; B and C do not remove it.
## Risks and rollback
A stale file could skip a healthy local server for up to DOWN_S (600 s): bounded by the existing window, and the retry path already clears the mark. Concurrent writers: os.replace is atomic and both write a later deadline, so no skip is lost. Keyed by profile name only, as the dict is today, so the sensitive-project loopback rule is unchanged. Rollback: delete the file read and write and restore the dict; nothing else reads the file.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, docs/map/files-lib-3.md, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, plugin/lib/sampo/cli.py; past FIXes T-8282.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_moons_scale.py add a test that marks a profile down in one loaded module copy, reloads the module (a new process view), and asserts _locals skips that profile; it fails now because the mark lives only in the dict.
2. [x] In plugin/lib/sampo/moonscale.py add _down_file() under state_dir(), _mark_down(name, until) and _is_down(name) that read and write the JSON file atomically and fall back to the in-process dict on OSError or ValueError; use them at line 623 and line 724.
3. [x] Clear the file where _down.clear() runs (around moonscale.py:1164); add a test for a corrupt file falling back without raising.
4. [x] Run test_moons_scale and check the DOWN_S assert at moonscale.py:1093 still holds; close with `sampo task finish` and the lens 'edge: an unwritable state dir still returns a local answer or a clean skip'.
## Resume here
<!-- auto -->
- 2026-12-02T10:38:46Z steps 4/4 done
- git: foreman/T-5758; 4 uncommitted: plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_moons_scale.py, plugin/tests/test_small_cards.py
- touched since last checkpoint: plugin/tests/test_moons_scale.py, .fm-scratch/measure.py
- failures met: t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: exa…
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_moons_scale -k test_a_down_mark_is_shared_across_processes` → red as expected (exit 1) · Ran 1 tests in 20.2s (1 jobs, 14 at a time; slowest: Route 0s; cpu 1.6 s; waited 17 s of 20 s wall for a slot (82%), 17 s summed over jobs) / FAILED (1 classes: test_moons_scale.Route) [ran] [tree 45637b222afc] [world c30dcdb9a4] (2026-12-02T09:40:08Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale -k test_a_down_mark_is_shared_across_processes` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 14 at a time; slowest: Route 1s; cpu 1.5 s) / OK [ran] [tree e98929c469a6] [world c30dcdb9a4] (2026-12-02T09:40:39Z)
- (step 3) `python3 plugin/tests/run.py test_moons_scale -k test_a_corrupt_or_odd_backoff -k test_a_timed_out_default_profile -k test_a_down_mark_is_shared` → exit 0 · Ran 3 tests in 14.8s (2 jobs, 14 at a time; slowest: KeepGrow 1s, Route 0s; cpu 2.1 s; waited 11 s of 15 s wall for a slot (75%), 18 s summed over jobs) / OK [ran] [tree f1aa454689a3] [world c30dcdb9a4] (2026-12-02T09:41:28Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale -k test_a_down_mark_is_shared -k test_a_failed_probe_marks -k test_a_shared_mark_stops` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 14 at a time; slowest: Route 1s; cpu 1.5 s) / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:55:56Z)
- (step 3) `python3 plugin/tests/run.py test_moons_scale -k test_a_corrupt_or_odd_backoff -k test_a_timed_out_default_profile` → exit 0 · Ran 2 tests in 3.3s (2 jobs, 14 at a time; slowest: KeepGrow 1s, Route 0s; cpu 2.0 s) / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:56:01Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale -k test_a_down_mark_is_shared -k test_a_failed_probe_marks -k test_a_shared_mark_stops` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: Route 1s; cpu 1.5 s) / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:56:05Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale -k test_a_corrupt_or_odd_backoff` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Route 0s; cpu 1.4 s) / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:56:09Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale -k test_a_timed_out_default_profile` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: KeepGrow 1s; cpu 1.7 s) / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:56:14Z)
- (step 4) `python3 plugin/tests/run.py test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 0 tests in 9.7s (0 jobs, 14 at a time; slowest: ; cpu 6.7 s); 189 more green in the cache / OK [ran] [tree 5eebc2c4d9db] [world c30dcdb9a4] (2026-12-02T09:56:29Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale -k test_a_corrupt_or_odd_backoff` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: Route 0s; cpu 1.4 s) / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:06:27Z)
- (step 3) `python3 plugin/tests/run.py test_moons_scale -k test_a_corrupt_or_odd_backoff -k test_a_timed_out_default_profile` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 14 at a time; slowest: KeepGrow 1s, Route 0s; cpu 1.9 s) / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:06:32Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale -k test_a_down_mark_is_shared -k test_a_failed_probe_marks -k test_a_shared_mark_stops` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: Route 0s; cpu 1.5 s) / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:06:50Z)
- (step 2) `python3 plugin/tests/run.py test_small_cards -k test_the_retry_after_a_wait_finds_no_shared` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: KeepCards 1s; cpu 1.7 s) / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:06:57Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 32 tests in 410.7s (6 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 20s, KitWithoutBrowser 11s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 32.6 s; waited 382 s of 411 s wall for a slot (93%), 834 s summed over jobs); 235 more green in the cache / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:13:53Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 32 tests in 410.7s (6 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 20s, KitWithoutBrowser 11s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 32.6 s; waited 382 s of 411 s wall for a slot (93%), 834 s summed over jobs); 235 more green in the cache / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:13:53Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 32 tests in 410.7s (6 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 20s, KitWithoutBrowser 11s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 32.6 s; waited 382 s of 411 s wall for a slot (93%), 834 s summed over jobs); 235 more green in the cache / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:13:53Z)
- (step 4) `python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 267 more green in the cache / OK [ran] [tree 02520483c194] [world c30dcdb9a4] (2026-12-02T10:14:57Z)
- (step 4) `python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → ✗ exit 1 · Ran 218 tests in 320.2s (45 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 16s, KitWithoutBrowser 9s, ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s; cpu 59.5 s; waited 302 s of 320 s wall for a slot (94%), 2549 s summed over jobs; left free slots to others: a priority run 6 s of 320 s wall); 51 more green in the cache / FAILED (1 classes: test_moons_scale.Route) [ran] [tree 5970873a4fdc] [world c30dcdb9a4] (2026-12-02T10:25:08Z)
- (step 4) `python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 186 tests in 226.7s (41 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 18s, KitWithoutBrowser 8s, ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s; cpu 53.8 s; waited 209 s of 227 s wall for a slot (92%), 2316 s summed over jobs; left free slots to others: a priority run 9 s of 227 s wall); 83 more green in the cache / OK [ran] [tree c303ab41ac72] [world c30dcdb9a4] (2026-12-02T10:34:21Z)
- (ac 1) `timeout 580 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held 2>&1 | tail -8` → exit 0 · Ran 269 tests in 263.8s (52 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 19s, KitWithoutBrowser 10s, ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s; cpu 66.2 s; waited 247 s of 264 s wall for a slot (94%), 2713 s summed over jobs; left free slots to others: a priority run 6 s of 264 s wall); 2 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:46:08Z)
- (ac 2) `timeout 580 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held 2>&1 | tail -8` → exit 0 · Ran 269 tests in 263.8s (52 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 19s, KitWithoutBrowser 10s, ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s; cpu 66.2 s; waited 247 s of 264 s wall for a slot (94%), 2713 s summed over jobs; left free slots to others: a priority run 6 s of 264 s wall); 2 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:46:08Z)
- (ac 3) `timeout 580 python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held 2>&1 | tail -8` → exit 0 · Ran 269 tests in 263.8s (52 jobs, 14 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 19s, KitWithoutBrowser 10s, ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s; cpu 66.2 s; waited 247 s of 264 s wall for a slot (94%), 2713 s summed over jobs; left free slots to others: a priority run 6 s of 264 s wall); 2 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:46:08Z)
- (step 4) `python3 plugin/tests/run.py test_small_cards test_moons_scale test_moons_ground test_moons_held` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 14 at a time; slowest: ; cpu 7.3 s); 271 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:47:09Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 14 at a time; slowest: ; cpu 6.6 s); 172 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:47:22Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 0 tests in 9.5s (0 jobs, 14 at a time; slowest: ; cpu 6.7 s); 172 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:47:33Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 0 tests in 9.8s (0 jobs, 14 at a time; slowest: ; cpu 6.7 s); 172 more green in the cache / OK [ran] [tree 671d8ff9c8c5] [world c30dcdb9a4] (2026-12-02T10:47:45Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → ✗ exit 124 · not run class: test_moons_scale.KeepGrow.test_keep_holds_the_grow_lock_through_its_rounds / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:35:22Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → ✗ exit 124 · not run class: test_moons_scale.KeepGrow.test_keep_holds_the_grow_lock_through_its_rounds / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:35:22Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → ✗ exit 124 · not run class: test_moons_scale.KeepGrow.test_keep_holds_the_grow_lock_through_its_rounds / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:35:22Z)
## Log
- 2026-11-22T08:14:58Z created
- 2026-12-01T03:47:59Z set scope=['plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moons_scale.py']
- 2026-12-02T09:33:40Z lane: ~/.claude/foreman.lanes/T-5758 on foreman/T-5758
- 2026-12-02T09:33:51Z focused
- 2026-12-02T09:33:51Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T09:34:15Z focused
- 2026-12-02T09:39:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5758.builder.md
- 2026-12-02T10:01:01Z scope: smallcards.py:779 is a second caller of moonscale's shared down mark (its retry cleared only _down, so a marked writer was never asked again): widened to plugin/lib/sampo/smallcards.py and plugin/tests/test_small_cards.py
- 2026-12-02T10:01:02Z set scope=['plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moons_scale.py', 'plugin/lib/sampo/smallcards.py', 'plugin/tests/test_small_cards.py']
- 2026-12-03T04:38:22Z blocked: T-5758 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T10:34:03Z (?); attempt 2 at 2026-12-02T17:14:33Z (?)
- 2026-12-03T05:21:53Z lane removed: ~/.claude/foreman.lanes/T-5758 (branch foreman/T-5758 kept: not merged)
- 2026-12-03T05:24:19Z unblocked
- 2026-12-03T05:37:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5758.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3971 [FEATURE M, active, 4 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section — lesson: A stage that ca…
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6746 [FIX M, active, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- decision 2026-11-28: [cites: user steer 2026-11-25: every failed turn and command across all sessions, multichain sequences into cards and automations] [check: python3 p…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_moons_ground.py, plugin/tests/test_moons_held.py, plugin/tests/test_moons_scale.py, plugin/tests/test_small_c…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py; re-ground the plan against them before editing
