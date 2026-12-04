---
id: T-3019
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/web/live/live.js, plugin/web/live/live.css, plugin/tests/test_live_page.py]
depends_on: [T-3055, T-3092]
source: discovered
created: 2026-11-04T20:31:43Z
updated: 2026-11-19T16:29:22Z
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-18T14:52:21Z
plan0_scope: [plugin/web/live/live.js, plugin/web/live/live.css, plugin/tests/test_live_page.py]
lane_stop: merged 2026-11-19T12:23:31Z
verified: strong
unproven: [meaning, perf-typed, ui-unshot]
lane_verified: 8e1708c096dc0a17fc766c7de6fc7d1a4bd51271
---
# Live page polish from its review: cap the animation loop near 30 fps when nothing moves…
## Raw request
> Live page polish from its review: cap the animation loop near 30 fps when nothing moves (an always-open tab burns CPU) and record a frame-time measurement; raise the 9-10.5px labels to 11px; keep the focus plaque off Jeff's towers below 1400px
## Interpretation
Reading 1 (taken): three polish items from the live page's review, now for the forge theme (opt-in since T-3055) and anything still animating in the modern one: the scene's loop drops to about 30 fps when nothing moves and a frame-time measurement is recorded; labels under 11px become 11px; the focus plaque stays off Jeff's towers below 1400px. Reading 2 (ruled out): drop the forge scene: the user kept it as a setting.
## Assumptions (confidence)
## Acceptance criteria
- [x] The forge scene's loop runs at about 30 fps or less when nothing moves, and a test records frame times (median and p95) with the page idle — verify with `python3 plugin/tests/run.py test_live_page`
- [x] No page text in either theme (the forge, the board's DOM, the network view) and no label on the forge scene or the network canvas is under 11px; the board's painted panels' canvas text is its own captured task — verify with `python3 plugin/tests/run.py test_live_page`
- [x] Below 1400px the focus plaque never covers Jeff's towers — verify with `python3 plugin/tests/run.py test_live_page`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the idle-redraw rule T-3034 gave the Network view, applied to the forge scene's loop; a frame-time probe in the page tests; a CSS floor for label sizes; the plaque's layout rule at 1400px: likely outcome: a small diff after the redesign lands. 2) do less: labels only: fails if: an always-open forge tab keeps burning CPU. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] idle frame cap with a frame-time test, label floor, plaque rule (tests first)
## Resume here
## Docs impact
none (the live page's behaviour; CHANGELOG)
## Verification evidence
- `python3 plugin/tests/run.py test_live_page -k test_the_plaque_leaves -k test_no_text_under_11px -k test_the_forge_idles` → ✗ exit 1 · Ran 10 tests in 94.6s (10 jobs, 8 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 91s, Page.test_the_plaque_leav … slots to others: a priority run 2 s of 95 s wall) / FAILED (10 classes: test_live_page.Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times, test_live_page.Page.test_the_plaque_leaves_jeffs_towers_clear_on_a_laptop, test_live_page.Page.test_no_text_under_11px_in_the_network_view, test_live_page.Page.test_no_text_under_11px_on_the_board_on_a_phone, test_live_page.Page.test_the_plaque_leaves_jeffs_towers_clear_on_a_tablet, +5 more) (start tree + this task's tests) [ran] [tree f784629d3107] [world c30dcdb9a4] (2026-11-18T15:51:16Z)
- `python3 plugin/tests/run.py test_live_page -k test_the_plaque_leaves -k test_no_text_under_11px -k test_the_forge_idles` → exit 0 · Ran 10 tests in 18.4s (10 jobs, 8 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 18s, Page.test_no_text_under_11px_in_the_network_view 3s, Page.test_the_plaque_leaves_jeffs_towers_clear_on_a_small_laptop 2s; cpu 81.8 s; waited 8 s of 18 s wall for a slot (43%), 30 s summed over jobs; left free slots to others: a priority run 2 s of 18 s wall) / OK [ran] [tree f784629d3107] [world c30dcdb9a4] (2026-11-18T15:51:16Z)
- (step 1) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 42 tests in 74.8s (42 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 25s; cpu 346.7 s; waited 70 s of 75 s wall for a slot (94%), 238 s summed over jobs); 11 more green in the cache / OK [ran] [tree f784629d3107] [world c30dcdb9a4] (2026-11-18T15:52:32Z)
- `python3 plugin/tests/run.py test_live_page -k test_the_plaque_leaves -k test_no_text_under_11px -k test_the_forge_idles -k test_a_list_its_panel_cuts` → ✗ exit 1 · Ran 11 tests in 254.2s (11 jobs, 8 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 91s, Page.test_the_plaque_lea … 4 s wall for a slot (8%), 93 s summed over jobs) / FAILED (11 classes: test_live_page.Page.test_a_list_its_panel_cuts_fades_out_at_the_cut, test_live_page.Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times, test_live_page.Page.test_no_text_under_11px_in_the_network_view, test_live_page.Page.test_no_text_under_11px_on_the_forge_at_a_desktop, test_live_page.Page.test_the_plaque_leaves_jeffs_towers_clear_on_a_short_screen, +6 more) (start tree + this task's tests) [ran] [tree 193e8f2b439a] [world c30dcdb9a4] (2026-11-18T15:59:57Z)
- `python3 plugin/tests/run.py test_live_page -k test_the_plaque_leaves -k test_no_text_under_11px -k test_the_forge_idles -k test_a_list_its_panel_cuts` → exit 0 · Ran 11 tests in 24.8s (11 jobs, 8 at a time; slowest: Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 23s, Page.test_no_text_under_11px_in_the_network_view 4s, Page.test_no_text_under_11px_on_the_board_on_a_phone 2s; cpu 66.7 s; waited 17 s of 25 s wall for a slot (68%), 74 s summed over jobs) / OK [ran] [tree 193e8f2b439a] [world c30dcdb9a4] (2026-11-18T15:59:57Z)
- (step 1) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 54 tests in 97.3s (44 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 44s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 26s; cpu 320.7 s; waited 75 s of 97 s wall for a slot (78%), 338 s summed over jobs) / OK [ran] [tree 193e8f2b439a] [world c30dcdb9a4] (2026-11-18T16:01:35Z)
- (audit self) `intent: idle forge about 30 fps (idle intervals only, median >= 28 ms asserted), no text under 11px in the forge, the board DOM and the network view (desktop and phone), the plaque never on Jeff's towers at 820-1366 widths; the board's painted canvas panels split out as a held capture. adversary: a new sub-11px size anywhere in the DOM or on the scene/network canvas is caught by the scan (checkVisibility, SVG scaled by its CTM); busy frames can't mask a broken cap; a label at the stage edge moves above/below or is dropped, never off-stage or under the plaque/legend. edge: still mode paints once; hidden tab stops the loop; no ResizeObserver falls back to window resize; moreHint skips lists that scroll sideways (the narrow rail keeps its own mask) and drops the fade at a list's end. operator: no new settings or files; per frame stirring() walks the nodes once (tens) and idle draws halve; moreHint reads one computed style per list update (5 lists). maintainer: sampo task prove: 11 selected tests red on the start tree, green now; mutations IDLE_DT=0 (median 19.8 ms, red) and no covers (label under the legend, red); onStage() is the one helper for the plaque's box and the covers; I looked at the forge 1366/1440/390 shots myself` → pass: no open findings; the shot review found two layout regressions of the 11px floor (labels off the stage, the Sessions row cut) and both are fixed with tests [tree 193e8f2b439a] (2026-11-18T16:05:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_agents test_away test_bench test_bench_family test_board test_board_hooks test_board_posture test_board_verbs test_bus test_cli test_cloned_config test_code_hardening test_context_tax test_contract test_design_surfaces test_design_tokens test_docs test_doctor test_ecosystem test_edit_cards test_exam test_exam_gap test_firewall test_genesis test_guard test_headroom test_hooks test_instruments test_lanes test_left_out test_library test_live test_live_page test_models test_motion_verify test_pause_both test_pause_owner test_playbook_check test_playbook_machinery test_profile test_prompt_lock test_readme test_readme_figures test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_rewind test_risk test_robustness test_round_f test_round_g test_sampo_spelling test_scaffold test_scout test_second test_setup test_smoke test_smoke_profiles test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_unattended test_visibility && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [31.86s] [ran] [tree 193e8f2b439a] [world c30dcdb9a4] (2026-11-18T16:43:03Z)
- (ac 1) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 43 tests in 85.1s (43 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 48s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 39s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s; cpu 328.2 s; waited 74 s of 85 s wall for a slot (87%), 234 s summed over jobs); 12 more green in the cache / OK [ran] [tree 012ad90a3696] [world c30dcdb9a4] (2026-11-19T12:25:53Z)
- (ac 2) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 43 tests in 85.1s (43 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 48s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 39s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s; cpu 328.2 s; waited 74 s of 85 s wall for a slot (87%), 234 s summed over jobs); 12 more green in the cache / OK [ran] [tree 012ad90a3696] [world c30dcdb9a4] (2026-11-19T12:25:53Z)
- (ac 3) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 43 tests in 85.1s (43 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 48s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 39s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s; cpu 328.2 s; waited 74 s of 85 s wall for a slot (87%), 234 s summed over jobs); 12 more green in the cache / OK [ran] [tree 012ad90a3696] [world c30dcdb9a4] (2026-11-19T12:25:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6be332cc4)` → as recorded before the merge, after lane tip 6be332cc4 [tree 012ad90a3696] (2026-11-19T12:25:53Z)
## Log
- 2026-11-04T20:31:43Z created
- 2026-11-05T02:09:33Z set depends_on=['T-3055', 'T-3092'], scope=['plugin/web/live/live.js', 'plugin/web/live/live.css', 'plugin/tests/test_live_page.py']
- 2026-11-05T02:09:35Z planned: it has criteria and steps
- 2026-11-05T02:09:35Z set approved=True
- 2026-11-05T02:09:35Z blocked: after T-3055 (merging) and T-3092 (modern charts), which rewrite the same live.js and live.css
- 2026-11-18T11:38:23Z reopened: its dependencies are closed
- 2026-11-18T14:52:13Z lane: ~/.claude/foreman.lanes/T-3019 on foreman/T-3019
- 2026-11-18T14:52:21Z focused
- 2026-11-18T14:52:21Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-18T15:07:12Z steer: the board's painted panels draw about 100 canvas texts at 7-10px on hand-laid line pitches (board.js, T-3659's design); re-laying nine panels at 11px is its own M task with shots, so AC2 here covers all DOM text in both themes (live.css, board.css) and the forge scene's and network's canvas labels; the board's canvas text is captured
- 2026-11-18T15:07:19Z criterion 2 text: No label on the live page is under 11px in either theme → No page text in either theme (the forge, the board's DOM, the network view) and no label on the forge scene or the network canvas is under 11px; the board's painted panels' canvas text is its own captured task
- 2026-11-18T15:57:45Z scope: board.css holds five of the board's sub-11px sizes, which criterion 2 (no page text under 11px in either look) covers
- 2026-11-18T19:57:30Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 602 affected test module(s), failing test_code_tui.FirstRun, test_core.LazyPatterns, test_guard_exec_vectors.BuilderCheckConfine, test_hooks.StageClock, test_kalevala.KalevalaWatch, test_live_page.Page, test_map_room.MapRoom, test_night.KalevalaNight, 4 left out; blamed: it changed plugin/tests/test_live_page.py, the failing test
    FAIL: test_the_plaque_leaves_jeffs_towers_clear_on_a_short_screen (test_live_page.Page.test_the_plaque_leaves_jeffs_towers_clear_on_a_short_screen)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-scratch-1000/foreman-4a056f/sampo-train-xjsrhigc/plugin/tests/test_live_page.py", line 763, in test_the_plaque_leaves_jeffs_towers_clear_on_a_short_screen
        self.plaque_clear((1280, 720))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
      File "/tmp/sampo-scratch-1000/foreman-4a056f/sampo-train-xjsrhigc/plugin/tests/test_live_page.py", line 757, in plaque_clear
        self.assertFalse(j[0] < f[2] and j[2] > f[0] and j[1] < f[3] and j[3] > f[1], f"{where}: the plaque {f} covers Jeff's towers {j}")
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: True is not false : at 1280x720: the plaque [36.8125, 231.453125, 459.15625, 346.515625] covers Jeff's towers [155.80625, 344.5625, 216.00625, 445.2625]
    
    ----------------------------------------------------------------------
    Ran 1 test in 1.513s
    
    FAILED (failures=1)
- 2026-11-19T12:23:31Z merged foreman/T-3019 in merge train
- 2026-11-19T12:26:00Z done
- 2026-11-19T12:26:04Z committed d8597788b (1 file)
- 2026-11-19T12:26:07Z lane removed: ~/.claude/foreman.lanes/T-3019
- 2026-11-19T16:29:22Z verified: the full suite is green on 787233b4a, which contains 8e1708c09
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2999-review: Verdict** — approve with nits. I found no HIGH or CRITICAL defects. The test file shows the acceptance criterion is covered. I did not run it. [s…
- T-3055 [FEATURE M, done, 3 steps] Live page part 1: a modern theme by default (clean dashboard shell, tokens, type, layout) and the forge look as a setting (T-3054) — le…
- playbook 3D on the web: a designed scene that never breaks the page (fm playbooks show ui/scene-3d)
- decision 2026-11-03: [revisited: two forge versions side by side] [cites: user steer 2026-11-03: I like the fully animated one, super improve it entirely, make that the …
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_cli.py, plugin/tests/test_design_surfaces.py, plugin/tests/test_design_tokens.py, plugin/tests/test_docs.py, p…
## Preflight
Changed in scope since this was planned (2026-11-04): plugin/tests/test_live_page.py, plugin/web/live/live.css, plugin/web/live/live.js; re-ground the plan against them before editing
## Close fields
CHANGELOG: The live page's forge scene draws about 30 frames a second while nothing is in flight (its embers, smoke and hammer need no more) and every frame again for a spark, an arrival or a pulse; it reports its idle frame times on the canvas. No page text in either look is under 11px, nor any label on the forge or the network canvas. Below 1400px the focus plaque is tighter and Jeff's towers stand shorter under its edge, so it never covers them. The forge's labels stay on the stage and off the plaque and the legend, and a list its panel cuts fades out at the cut instead of showing a half row.
TITLE: The forge idles at 30 fps, its text is 11px or more, and the plaque keeps off Jeff's towers (T-3019)
LESSON: A frame cap measured over a ring of all frames reads the busy ones too: keep the idle frames' intervals apart, or a loaded machine's median says nothing about the cap.
NUMBERS: 13 new page tests (54 in test_live_page); 33 CSS sizes raised to 11px; idle median about 30-40 ms per frame under load 30+ (uncapped 19.8 ms on the same machine); the plaque overlapped the towers by 19px at 1366x768 and 16px at 1280x720; the Sessions list ran 75px past its panel at 1440x900 once its text was 11px
DOCS: none (the live page's behaviour; CHANGELOG)
INSIGHT: Raising a floor (11px text) moves every box that held the old size: the shots, not the size test, found the labels pushed off the stage and the Sessions row cut, so each size change gets a look at every panel it touches.
DIFFERENTLY: Count a criterion's surfaces (here the board's ~100 canvas texts) before taking an S tier, and shoot every width before the first commit, not after.
## Measurements
13 new page tests (54 in test_live_page); 33 CSS sizes raised to 11px; idle median about 30-40 ms per frame under load 30+ (uncapped 19.8 ms on the same machine); the plaque overlapped the towers by 19px at 1366x768 and 16px at 1280x720; the Sessions list ran 75px past its panel at 1440x900 once its text was 11px
## Lessons
- A frame cap measured over a ring of all frames reads the busy ones too: keep the idle frames' intervals apart, or a loaded machine's median says nothing about the cap.
## Files touched
- plugin/tests/test_live_page.py
- plugin/web/live/live.css
- plugin/web/live/live.js
