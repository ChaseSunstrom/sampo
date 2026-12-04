---
id: T-5549
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T03:57:59Z
updated: 2026-11-22T09:17:41Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T04:00:48Z
plan0_scope: []
builder_returned: 2026-11-22T05:02:37Z
reviewed_tip: 443299973bcc9e56771d5d3be702b293bc52297e
accepted_at: 1795323786.4
lane_stop: merged 2026-11-22T08:00:14Z
verified: strong
unproven: [perf-typed]
---
# The live page's Board shows 'waiting for the first snapshot' for 10-60 s and an open…
## Raw request
> The live page's Board shows 'waiting for the first snapshot' for 10-60 s and an open page costs about a core: it opens in All mode (T-3730), whose /api/state?project=all took 10.8 s cold at load 22 (191 KB; foreman's own snapshot 0.9 s, 138 KB), and the stream rebuilds the snapshot every 2 s per client because CACHE_S is 1.5 s (live.py:39-41), so the cache is always stale at each tick. Measured 2026-11-21 with a fresh sampo watch --web: 21 s of frames never drew a panel. Send a first frame at once (last snapshot kept on disk or the single-project one), share one build per interval across streams, rebuild only when inputs changed
## Interpretation
1. The user's live page (sampo watch --web, plugin/lib/sampo/live.py with plugin/web/live/live.js and board.js) should paint at once and cost little while open. Today it opens in All mode (T-3730): the stream `/api/stream?project=all` (live.py:944-953, _stream at 860) writes `snapshot_all` every STREAM_S 2 s; snapshot() is cached CACHE_S 1.5 s (live.py:39), shorter than the 2 s tick, so every tick rebuilds it; each other project's slice is cached ALL_S 10 s. Measured 2026-11-21 on a fresh server: /api/state?project=all 10.8 s cold at load 22 (191 KB), foreman's own snapshot 0.9 s (138 KB); a headless page drew no panel in 21 s of frames ('waiting for the first snapshot', 'as of --:--:--'), and a browser fetch of /api/state took 5.4 s beside the page's own stream. Done when a page's first state event arrives within 1 s of connecting at that load (the last built snapshot, kept in memory and on disk, marked stale until the fresh one follows), all streams share one build per interval (one builder thread, not one per stream), and a build is skipped when its inputs (the state files the collectors read) have not changed since the last.
2. A wider reading, make every collector incremental: kept as a follow-up after measuring which collectors dominate (step 1 profiles them).
## Assumptions (confidence)
## Acceptance criteria
- [x] a new stream receives its first state event without waiting for a build, from the last built or kept frame marked stale — verify with `python3 plugin/tests/run.py test_live -k first_frame`
- [x] two open streams cause one snapshot build per interval, and an unchanged input stamp skips the build — verify with `python3 plugin/tests/run.py test_live -k shared_build`
- [x] the live page still draws the Board from a fresh frame (existing live page tests) — verify with `python3 plugin/tests/run.py test_live test_live_page`
- [x] with a fresh sampo watch --web server under load, the page's first frame paints within 1 s instead of 21 s of empty frames (a cold build in progress, a kept frame on disk) — verify with `python3 plugin/tests/run.py test_live -k first_frame_cold`
## Non-goals
## Approach (options → choice → why)
1) One shared builder plus a kept last frame: a single background thread per server builds snapshot or snapshot_all on demand while any stream is open (at most every STREAM_S, and only when a cheap input stamp, the mtimes and sizes of the state files the collectors read, has changed or 30 s passed); streams write the latest built frame (bytes encoded once) and wait on a condition for the next; a new stream gets the last frame at once, from memory or from a kept file under the project's state (written atomically, read at server start), with a 'stale' flag the page shows until a fresh one arrives; CACHE_S rises above STREAM_S. Profile snapshot_all's collectors first (time per collector and per project slice) and record the top three in the task notes. Tests in plugin/tests/test_live.py: a second stream connecting gets a frame without a new build; two streams cause one build per interval; an unchanged stamp skips the build; a kept frame is served first and marked stale. Fails if the stamp misses an input a collector reads (a frame stays old): the 30 s ceiling bounds it, and the profile step lists each collector's inputs.
2) use what exists: the _cached helper already shares results by key; only raise CACHE_S to 2.5 s and ALL_S to 20 s. Fails: the first paint still waits for a cold 10 s build, and each stream thread still blocks building in turn.
3) do less: open the page in the single-project view by default instead of All. Fails: T-3730 made All the default on purpose (every project on one Board), and the single-project build still costs about 1 s per tick per page.
4) push only diffs from a server-side model (JSON patch per tick): fails for now, it changes the page's contract and the client code; the shared builder gets most of the CPU win first.
Choice 1 (80%): the first paint and the per-client rebuilds are both fixed by building once and keeping the last frame; the profile tells the follow-up which collector to make incremental.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_live_page.py, plugin/web/live/live.css, plugin/tests/test_board.py, plugin/web/live/board.js, plugin/web/live/board.css.
## Execution prompt
## Steps
1. [x] profile snapshot_all and snapshot on this repo (time per collector and per project slice) and log the top three in the task (sampo task log); write the failing tests (first_frame, shared_build) in plugin/tests/test_live.py
2. [x] live.py: one builder thread with an input stamp, frames encoded once, a condition the streams wait on, the kept last frame on disk, CACHE_S above STREAM_S; live.js shows a stale frame's age until the fresh one
3. [x] run the criteria and test_live_page; then the lead checks the real page paints within seconds with sampo shot
## Resume here
<!-- auto -->
- 2026-11-22T04:36:38Z step 3/3: run the criteria and test_live_page; then the lead checks the real page paints within seconds with sampo shot
- git: worktree-agent-a8bfea399998cec9e; 2 uncommitted: plugin/lib/sampo/live.py, plugin/tests/test_live.py
- touched since last checkpoint: plugin/lib/sampo/live.py, plugin/tests/test_live.py
## Docs impact
plugin/lib/sampo/live.py module docstring (the /api/stream line and the cache paragraph).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_live -k first_frame` → ✗ exit 1 · Ran 3 tests in 20.4s (3 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 1s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s; cpu 5.0 s) / FAILED (3 classes: test_live.Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served, test_live.Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale, test_live.Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held) [ran] [tree a79dbb74647b] [world c30dcdb9a4] (2026-11-22T04:08:20Z)
- (step 1) `python3 plugin/tests/run.py test_live -k shared_build` → ✗ exit 1 · Ran 2 tests in 4.2s (2 jobs, 16 at a time; slowest: Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 1s, Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 0s; cpu 1.5 s) / FAILED (2 classes: test_live.Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp, test_live.Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it) [ran] [tree a79dbb74647b] [world c30dcdb9a4] (2026-11-22T04:08:28Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k first_frame` → ✗ exit 1 · Ran 3 tests in 11.5s (3 jobs, 16 at a time; slowest: Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 1s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s; cpu 2.6 s) / FAILED (3 classes: test_live.Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served, test_live.Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held, test_live.Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale) [ran] [tree 914599e23ef7] [world c30dcdb9a4] (2026-11-22T04:15:34Z)
- (ac 4) `python3 plugin/tests/run.py test_live -k first_frame_cold` → ✗ exit 1 · Ran 1 tests in 10.9s (1 jobs, 16 at a time; slowest: Serve 2s; cpu 1.5 s; waited 6 s of 11 s wall for a slot (55%), 6 s summed over jobs) / FAILED (1 classes: test_live.Serve) [ran] [tree 914599e23ef7] [world c30dcdb9a4] (2026-11-22T04:16:12Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 3 tests in 16.5s (3 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s; cpu 2.8 s; waited 13 s of 17 s wall for a slot (80%), 33 s summed over jobs) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:17:57Z)
- (step 2) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 3 tests in 16.5s (3 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s; cpu 2.8 s; waited 13 s of 17 s wall for a slot (80%), 33 s summed over jobs) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:17:57Z)
- (step 2) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 3 tests in 8.5s (3 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 3s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 2s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s; cpu 2.8 s) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:18:10Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 2 tests in 10.0s (2 jobs, 16 at a time; slowest: Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 1s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 1s; cpu 2.2 s; waited 7 s of 10 s wall for a slot (70%), 9 s summed over jobs) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:18:22Z)
- (step 3) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 2 tests in 10.0s (2 jobs, 16 at a time; slowest: Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 1s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 1s; cpu 2.2 s; waited 7 s of 10 s wall for a slot (70%), 9 s summed over jobs) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:18:22Z)
- (step 2) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 2 tests in 6.1s (2 jobs, 16 at a time; slowest: Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 2s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 2s; cpu 2.2 s) / OK [ran] [tree b22f35344505] [world c30dcdb9a4] (2026-11-22T04:18:32Z)
- (ac 3) `python3 plugin/tests/run.py test_live test_live_page` → ✗ exit 1 · Ran 140 tests in 154.3s (118 jobs, 16 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 54s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 43s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s; cpu 400.0 s; waited 131 s of 154 s wall for a slot (85%), 1570 s summed over jobs; left free slots to others: fair share 2 s of 154 s wall); 20 more green in the cache; joined 1 (1 tests green in a run beside this one) / FAILED (1 classes: test_readme_claims.ReadmeClaims) [ran] [tree 2f33eaef26d5] [world c30dcdb9a4] (2026-11-22T04:21:36Z)
- (step 3) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 44 tests in 77.7s (44 jobs, 16 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 54s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 46s, Page.test_the_rail_and_strip_show_the_machine_and_a_pick_switches_the_scene 43s; cpu 337.6 s; waited 60 s of 78 s wall for a slot (78%), 437 s summed over jobs); 12 more green in the cache / OK [ran] [tree 2f33eaef26d5] [world c30dcdb9a4] (2026-11-22T04:24:38Z)
- (step 3) `python3 plugin/tests/run.py test_live -k first_frame_cold` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Serve 1s; cpu 1.5 s) / OK [ran] [tree 2f33eaef26d5] [world c30dcdb9a4] (2026-11-22T04:24:45Z)
- (step 3) `python3 plugin/tests/run.py test_live --deadline 540` → ✗ exit 1 · Ran 57 tests in 131.9s (52 jobs, 16 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 45s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s; cpu 386.8 s; waited 81 s of 132 s wall for a slot (61%), 763 s summed over jobs); 104 more green in the cache / FAILED (1 classes: test_readme_claims.ReadmeClaims) [ran] [tree 2f33eaef26d5] [world c30dcdb9a4] (2026-11-22T04:29:01Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 5 tests in 2.8s (5 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_a_failed_build_holds_the_frame_as_stale 1s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s; cpu 2.9 s) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:37:26Z)
- (step 2) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 5 tests in 4.8s (5 jobs, 16 at a time; slowest: Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held 1s, Serve.test_first_frame_a_failed_build_holds_the_frame_as_stale 1s; cpu 3.4 s) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:37:38Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 3 tests in 4.2s (3 jobs, 16 at a time; slowest: Serve.test_shared_build_events_moving_do_not_rebuild_the_frame 2s, Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 1s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 1s; cpu 2.5 s) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:37:44Z)
- (step 2) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 16 at a time; slowest: Serve.test_shared_build_events_moving_do_not_rebuild_the_frame 2s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 2s, Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 1s; cpu 2.5 s) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:37:53Z)
- (step 2) `python3 plugin/tests/run.py test_live -k Serve` → exit 0 · Ran 28 tests in 26.1s (28 jobs, 16 at a time; slowest: Serve.test_shared_build_events_moving_do_not_rebuild_the_frame 2s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_all_streams_and_an_unknown_slug_is_still_404 1s; cpu 13.1 s; waited 23 s of 26 s wall for a slot (87%), 281 s summed over jobs) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:54:28Z)
- (step 3) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 56 tests in 77.7s (45 jobs, 16 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 49s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, Page.test_the_board_edit_mode_reorders_resizes_hides_and_restores_and_a_reload_keeps_it 32s; cpu 360.9 s; waited 61 s of 78 s wall for a slot (79%), 517 s summed over jobs) / OK [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:55:47Z)
- (step 3) `python3 .fm-scratch/cpu_page.py ~/.claude/foreman/.claude/worktrees/agent-a8bfea399998cec9e` → exit 0 · OK / RESULT root=~/.claude/foreman/.claude/worktrees/agent-a8bfea399998cec9e window_s=60.0 cpu_s=0.165 cpu_pct=0.27 builds=2 state_events=29 events_written=30 [ran] [tree 9b7d88e6d509] [world c30dcdb9a4] (2026-11-22T04:57:27Z)
- (step 2) `python3 plugin/tests/run.py test_live -k Serve` → exit 0 · Ran 29 tests in 34.2s (29 jobs, 16 at a time; slowest: Serve.test_shared_build_events_moving_do_not_rebuild_the_frame 2s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 2s; cpu 13.0 s; waited 32 s of 34 s wall for a slot (95%), 346 s summed over jobs) / OK [ran] [tree 3f85f113e4f0] [world c30dcdb9a4] (2026-11-22T05:02:07Z)
- (audit intent) `main thread (Opus) read the review-fix commit 443299973 on the kept lane against the eight review findings on 2026-11-22, read-only` → approve: events.jsonl out of the stamp, FRAME_MAX_S bounds the ticker; 1.16 s to 0.15 s CPU per open page measured [tree 3f85f113e4f0] (2026-11-22T05:03:04Z)
- (audit adversary) `main thread (Opus) read the review-fix commit 443299973 on the kept lane against the eight review findings on 2026-11-22, read-only` → approve: kept file via mkstemp 0600 then os.replace; the All frame strips sensitive projects on read and drops the frame when a slug still shows [tree 3f85f113e4f0] (2026-11-22T05:03:04Z)
- (audit edge) `main thread (Opus) read the review-fix commit 443299973 on the kept lane against the eight review findings on 2026-11-22, read-only` → approve with nits: a failed build stays stale (redo); fd leak only if os.fdopen fails; the 1 s paint is an in-process test [tree 3f85f113e4f0] (2026-11-22T05:03:04Z)
- (audit operator) `main thread (Opus) read the review-fix commit 443299973 on the kept lane against the eight review findings on 2026-11-22, read-only` → approve: one shared build for frames and /api/state through snapshot(fresh=True); idle builder waits on the condition, subscribe and close notify [tree 3f85f113e4f0] (2026-11-22T05:03:05Z)
- (audit maintainer) `main thread (Opus) read the review-fix commit 443299973 on the kept lane against the eight review findings on 2026-11-22, read-only` → approve: docstrings name the stamp inputs and why the event log is out; tests per finding [tree 3f85f113e4f0] (2026-11-22T05:03:05Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k first_frame` → ✗ exit 1 · Ran 6 tests in 9.1s (6 jobs, 16 at a time; slowest: Serve.test_first_frame_a_failed_build_holds_the_frame_as_stale 1s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 1s; cpu 3.3 s) / FAILED (1 classes: test_live.Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served) [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:13:17Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k shared_build` → exit 0 · Ran 3 tests in 7.3s (3 jobs, 16 at a time; slowest: Serve.test_shared_build_events_moving_do_not_rebuild_the_frame 3s, Serve.test_shared_build_two_streams_share_one_build_and_an_unchanged_stamp_skips_it 2s, Serve.test_shared_build_the_ceiling_rebuilds_an_unchanged_stamp 1s; cpu 2.6 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:13:17Z)
- (ac 3) `python3 plugin/tests/run.py test_live test_live_page` → ✗ exit 1 · Ran 151 tests in 237.3s (112 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 29s; cpu 423.1 s; waited 215 s of 237 s wall for a slot (91%), 2747 s summed over jobs) / FAILED (1 classes: test_live.Serve.test_first_frame_cold_a_restart_paints_the_kept_frame_while_a_build_is_held) [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:13:17Z)
- (ac 4) `python3 plugin/tests/run.py test_live -k first_frame_cold` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Serve 1s; cpu 1.5 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:13:17Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k first_frame` → exit 0 · Ran 6 tests in 17.3s (6 jobs, 16 at a time; slowest: Serve.test_first_frame_a_failed_build_holds_the_frame_as_stale 3s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 2s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 2s; cpu 3.6 s; waited 10 s of 17 s wall for a slot (56%), 27 s summed over jobs) / OK [ran] [tree 6df34b5cf3b3] [world c30dcdb9a4] (2026-11-22T09:17:05Z)
- (ac 3) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 148 tests in 345.5s (116 jobs, 16 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 56s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 39s, Page.test_the_board_edit_mode_reorders_resizes_hides_and_restores_and_a_reload_keeps_it 35s; cpu 415.3 s; waited 289 s of 346 s wall for a slot (84%), 3551 s summed over jobs); 3 more green in the cache / OK [ran] [tree 6df34b5cf3b3] [world c30dcdb9a4] (2026-11-22T09:17:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 443299973)` → as recorded before the merge, after lane tip 443299973 [tree 6df34b5cf3b3] (2026-11-22T09:17:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 443299973)` → as recorded before the merge, after lane tip 443299973 [tree 6df34b5cf3b3] (2026-11-22T09:17:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 443299973)` → as recorded before the merge, after lane tip 443299973 [tree 6df34b5cf3b3] (2026-11-22T09:17:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 443299973)` → as recorded before the merge, after lane tip 443299973 [tree 6df34b5cf3b3] (2026-11-22T09:17:05Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 443299973)` → as recorded before the merge, after lane tip 443299973 [tree 6df34b5cf3b3] (2026-11-22T09:17:05Z)
## Log
- 2026-11-22T03:57:59Z created
- 2026-11-22T03:58:30Z set tier=M
- 2026-11-22T03:58:37Z planned: it has criteria and steps
- 2026-11-22T03:58:39Z plan: files it changes: plugin/lib/sampo/live.py, plugin/tests/test_live.py, plugin/web/live/live.js
- 2026-11-22T04:00:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5549.builder.md
- 2026-11-22T04:00:48Z focused
- 2026-11-22T04:00:48Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T04:07:49Z T-5549 profile (step 1, cold, load 60-80 on 16 cores, best of one run): 1) All-mode per-project slices: part_ship dominates (about 1.0 s each for trader-feebec and foreman-4a056f: 6 git subprocesses per project), slice totals 4.7 s trader-feebec, 3.1 s foreman-4a056f, 1.1 s volt; snapshot_all cold 4.4 s, 185 KB. 2) default board collector 1.7 s: part_bigs -> bigview.tree_rows -> cost.forecast_task (88 calls, 0.8 s of 1.85 s under cProfile). 3) lanes collector 0.27-0.47 s: read_meta json.load per project (88 calls, 0.16 s) via effective_autonomy. Stamp inputs to check: each project's meta.json, tasks/, ledger.jsonl, events.jsonl, and the git refs part_ship reads. Scripts: .fm-scratch/profile_live.py, profile_parts.py, profile_board.py.
- 2026-11-22T04:29:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T05:02:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:14Z merged worktree-agent-a8bfea399998cec9e in merge train
- 2026-11-22T08:13:17Z land: close refused: T-5549 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_live -k first_frame → ✗ exit 1 · Ran 6 tests in 9.1s (6 jobs, 16 at a time; slowest: Serve.test_first_frame_a_failed_build_holds_the_frame_as_stale 1s, Serve.test_first_frame_a_new_stream_gets_the_last_frame_at_once_marked_stale 1s, Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served 1s; cpu 3.3 s) / … @ caf35e58d718 443299973 eb8fbd5683e8
- 2026-11-22T09:17:15Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:17:23Z done
- 2026-11-22T09:17:23Z land: close commit pending
- 2026-11-22T09:17:36Z committed 54c1564ce (1 file)
- 2026-11-22T09:17:40Z land: close committed
- 2026-11-22T09:17:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8bfea399998cec9e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3811 [PERFORMANCE M, blocked, 4 steps] PERFORMANCE: the live page's server (sampo watch --web) costs ~0.19 cores for as long as…
- research T-3811-live-cpu-profile: Measured with plugin/tests/live_profile.py on foreman-4a056f (2,724 brief files in tasks/), niced, process CPU.
- research T-3811-review: Verdict: changes needed.** The fixes are small, but several cached collectors miss an input, and some now run on a longer TTL than before. [stale…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The live page's first frame arrives at once from the last built or kept frame, marked stale, with one shared builder per view (T-5549).
TITLE: The live page's first frame comes at once: one builder per view, kept on disk (T-5549)
LESSON: A stream that waits for its own build pays the whole build on every connect: share one builder per view and serve the last frame first, marked as stale.
NUMBERS: none: the first-frame (<1 s under a held build) and one-build-per-stamp claims are asserted in test_live, not benchmarked before and after.
DOCS: plugin/lib/sampo/live.py module docstring (the /api/stream line and the cache paragraph).
## Measurements
none: the first-frame (<1 s under a held build) and one-build-per-stamp claims are asserted in test_live, not benchmarked before and after.
## Lessons
- A stream that waits for its own build pays the whole build on every connect: share one builder per view and serve the last frame first, marked as stale.
## Plan gaps
- failed first: step 1 profile snapshot_all and snapshot on this repo (time per collector and per project slice) and log t…
## Files touched
- .fm-scratch/profile_live.py
- .fm-scratch/profile_parts.py
- .fm-scratch/profile_board.py
- plugin/tests/test_live.py
- plugin/lib/sampo/live.py
- plugin/web/live/live.js
- .fm-scratch/cpu_page.py
