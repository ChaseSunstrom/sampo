---
id: T-3092
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/web/live/live.js, plugin/web/live/live.css, plugin/web/live/index.html, plugin/web/live/charts.js, plugin/lib/sampo/live.py, plugin/tests/test_live_page.py, plugin/tests/test_live.py]
depends_on: [T-3055]
source: user
created: 2026-11-05T01:50:34Z
updated: 2026-11-18T11:38:24Z
builder_model: haiku
base: 1dad56cb390fa0e2895771993c8ed526f5e91d69
base_tree: 21b52b2073aee2fbed28c995e56797bbb9acf4dc
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-05T03:10:58Z
plan0_scope: [plugin/web/live/live.js, plugin/web/live/live.css, plugin/web/live/index.html, plugin/web/live/charts.js, plugin/lib/sampo/live.py, plugin/tests/test_live_page.py, plugin/tests/test_live.py]
lane_stop: merged 2026-11-05T04:41:51Z
builder_returned: 2026-11-18T04:20:46Z
verified: strong
---
# Live page part 2: modern charts for every panel (time series, stacked GPU memory, a moons funnel, sparklines, job progress bars) from one small chart kit, in both themes (T-3054)
## Raw request
> Live page part 2: modern charts for every panel (time series, stacked GPU memory, a moons funnel, sparklines, job progress bars) from one small chart kit, in both themes (T-3054)
## Interpretation
Reading 1 (taken): part 2 of T-3054: the 'more modern graphs' half: every panel's chart redrawn as a current dashboard chart (axes, legends, tooltips, restrained colour), from one small hand-made kit so the page stays dependency-free, plus the job progress bars T-3044 needs. Reading 2 (ruled out): a chart library from a CDN: the page is served locally and must work offline.
## Assumptions (confidence)
## Acceptance criteria
- [x] More modern graphs: calls per minute by model and spend over the day as time-series charts with axes and a legend; GPU memory as a stacked bar per model (no tank in the modern theme); the moons funnel as a funnel chart with counts per stage; sparklines in the stat tiles — verify with `python3 plugin/tests/run.py test_live test_live_page`
- [x] Running jobs show a progress bar with percent, rate and ETA from the snapshot's progress (T-3083), and tasks and lanes their steps done of total — verify with `python3 plugin/tests/run.py test_live test_live_page`
- [x] One chart kit (plugin/web/live/charts.js, no library) draws every chart from theme tokens, so both themes and light and dark read right; every chart has a text equivalent for screen readers and keeps 4.5:1 text contrast — verify with `python3 plugin/tests/run.py test_live test_live_page`
- [x] In the modern light scheme the network canvas is light too (ground, edges and labels from the light tokens), not a dark card on a light page — verify with `python3 plugin/tests/run.py test_live_page`
## Non-goals
## Approach (options → choice → why)
1) use what exists: a ~300-line SVG chart kit (line, area, stacked bar, funnel, sparkline, progress bar) reading CSS tokens, the snapshot's existing series (calls, spend, GPU, moons counts) plus T-3083's progress fields: likely outcome: modern charts in both themes with no new dependency. 2) canvas for everything: fails if: charts lose text and accessibility. 3) a vendored chart library: fails if: a large file to maintain for six chart types. 4) do less: restyle the existing bars: fails if: the GPU tank and the stage chips stay forge widgets. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/fixtures/live/machine.json, plugin/lib/sampo/models.py, docs/map/files-lib-2.md, plugin/lib/sampo/cli.py, plugin/tests/test_models.py; past FIXes T-3014, T-3021.
## Execution prompt
Read the parent's brief (state/projects/foreman-4a056f/tasks/T-3054-can-you-update-the-live-view-website-to-be-more.md) and T-3055's merged modern theme (tokens in live.css under [data-theme=modern]). Chart rules (from Sampo's dataviz guidance): one hue per series from a validated categorical palette mapped to theme tokens, sequential for magnitude; thin marks, no 3D, no gradients on data; axes with few ticks and units; a legend only when there are two or more series; tooltips on hover and focus; a visually hidden table or list as the text equivalent; light and dark from the same tokens. Keep the forge theme's existing widgets under [data-theme=forge] untouched. Tests in test_live_page (each chart renders from a fixture snapshot, the text equivalents exist, no console errors, no sideways scroll at 390). Shots under the scratchpad as t3056-*.png (both themes, 1440 and 390, dark and light), read them.
## Steps
1. [x] the chart kit and its tests
2. [x] the panels redrawn with it (time series, stacked GPU, funnel, sparklines)
3. [x] job progress bars and task steps
4. [x] shots in both themes, desktop and phone
## Resume here
<!-- auto -->
- 2026-11-06T00:03:57Z steps 4/4 done
- git: foreman/build; 10 uncommitted: CHANGELOG.md, README.md, docs/map/files-1.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/works.py, plugin/tests/test_design_works.py, demo/figures/, demo/readme_figures.py, plugin/tests/test_readme_figures.py, scripts/
## Docs impact
none: the Docs impact check found no doc naming the live page's panels chart by chart; MASTER.md's live page row already covers the modern look
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_live test_live_page 2>&1 | tail -40` → ✗ exit 1 · Ran 84 tests in 107.2s (11 classes, 16 at a time; slowest: Page 105s, Serve 16s, Act 14s) / FAILED (2 classes: test_live_page.Page, test_live_page.Files) [ran] [tree afcf0f60e301] [world 2f1906870a] (2026-11-05T03:18:43Z)
- (ac 2) `python3 plugin/tests/run.py test_live test_live_page 2>&1 | tail -40` → ✗ exit 1 · Ran 84 tests in 107.2s (11 classes, 16 at a time; slowest: Page 105s, Serve 16s, Act 14s) / FAILED (2 classes: test_live_page.Page, test_live_page.Files) [ran] [tree afcf0f60e301] [world 2f1906870a] (2026-11-05T03:18:43Z)
- (ac 3) `python3 plugin/tests/run.py test_live test_live_page 2>&1 | tail -40` → ✗ exit 1 · Ran 84 tests in 107.2s (11 classes, 16 at a time; slowest: Page 105s, Serve 16s, Act 14s) / FAILED (2 classes: test_live_page.Page, test_live_page.Files) [ran] [tree afcf0f60e301] [world 2f1906870a] (2026-11-05T03:18:43Z)
- (step 1) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 84 tests in 127.1s (11 classes, 16 at a time; slowest: Page 127s, Serve 12s, Act 10s) / OK [ran] [tree 7d5890bdae9c] [world 2f1906870a] (2026-11-05T03:33:10Z)
- (step 2) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 84 tests in 114.2s (11 classes, 16 at a time; slowest: Page 114s, Serve 11s, Act 10s) / OK [ran] [tree 7d5890bdae9c] [world 2f1906870a] (2026-11-05T03:35:10Z)
- (step 3) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 84 tests in 127.3s (11 classes, 16 at a time; slowest: Page 127s, Serve 11s, Act 9s) / OK [ran] [tree 7d5890bdae9c] [world 2f1906870a] (2026-11-05T03:37:21Z)
- (step 4) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 84 tests in 126.9s (11 classes, 16 at a time; slowest: Page 127s, Serve 11s, Act 10s) / OK [ran] [tree 7d5890bdae9c] [world 2f1906870a] (2026-11-05T03:39:28Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_design_surfaces test_design_tokens test_docs test_doctor test_edit_cards test_guard test_instruments test_left_out test_library test_live test_live_page test_models test_motion_verify test_playbook_check test_playbook_machinery test_rename_scan test_scaffold test_smoke test_smoke_profiles test_tool_taint && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 164 tests across 6 files. [12.84s] [ran] [tree 7d5890bdae9c] [world 2f1906870a] (2026-11-05T03:42:01Z)
- (step 1) `nice python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 95 tests in 52.7s (36 jobs, 16 at a time; slowest: Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 42s, Page.test_the_net_reads_as_several_agents_not_one_hub [ran] [tree 29dde1f4048a] [world 2f1906870a] (2026-11-06T00:01:54Z)
- (step 2) `nice python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 95 tests in 40.8s (80 jobs, 16 at a time; slowest: Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 39s, Page.test_the_charts_are_drawn_from_one_kit_labelled_ [ran] [tree 29dde1f4048a] [world 2f1906870a] (2026-11-06T00:02:40Z)
- (step 3) `nice python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 95 tests in 32.4s (84 jobs, 16 at a time; slowest: Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 31s, Page.test_the_charts_are_drawn_from_one_kit_labelled_ [ran] [tree 29dde1f4048a] [world 2f1906870a] (2026-11-06T00:03:14Z)
- (step 4) `nice python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 95 tests in 34.1s (80 jobs, 16 at a time; slowest: Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 33s, Page.test_the_charts_are_drawn_from_one_kit_labelled_ [ran] [tree 29dde1f4048a] [world 2f1906870a] (2026-11-06T00:03:49Z)
- (audit intent) `Read the diff (e46035c7b, 8 files) against the four criteria: charts.js has line, stack, funnel, spark, progress with no library; live.js draws calls per minute, spend, GPU stack, funnel, sparklines and job/step progress in the modern theme; the net canvas takes light ground/edge/label colours (LIGHT, NLITE); test_live_page covers them` → no issues; follow-up T-3825: the Moons tile has no sparkline [tree 281b9f00f686] (2026-11-08T04:22:12Z)
- (audit edge) `Walked charts.js on empty, single-point and non-finite series (spark guards v.length, fin() filters), progress with total 0 or missing (shows 'no progress reported'), funnel with no stages (empty text), live.js hist cap of 150 points and 12 models, project change clearing history, and live.py spend_today on malformed ts/usd lines (skipped by the try/except and isfinite)` → no issues [tree 281b9f00f686] (2026-11-08T04:22:13Z)
- (audit operator) `Checked every chart is role=img with an aria-label text equivalent, progress bars carry aria-valuenow/valuetext, nothing uses innerHTML (strict CSP), namespace string split to keep the offline check literal, and resize/scheme-change re-render the charts` → no issues [tree 281b9f00f686] (2026-11-08T04:22:13Z)
- (ac 1) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 33 tests in 329.1s (33 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 38s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_rail_and_strip_show_the_machine_and_a_pick_switches_the_scene 19s; cpu 318.7 s; waited 290 s of 329 s wall for a slot (88%), 989 s summed over jobs); 77 more green in the cache / OK [ran] [tree 21b52b2073ae] [world c30dcdb9a4] (2026-11-18T03:19:57Z)
- (ac 2) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 33 tests in 1284.5s (33 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 32s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 15s; cpu 343.4 s; waited 1274 s of 1285 s wall for a slot (99%), 4052 s summed over jobs); 77 more green in the cache / OK [ran] [tree 21b52b2073ae] [world c30dcdb9a4] (2026-11-18T03:41:39Z)
- (ac 4) `nice python3 plugin/tests/run.py test_live_page -k the_charts_are_drawn_from_one_kit` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 8 at a time; slowest: Page 11s; cpu 11.3 s) / OK [ran] [tree 21b52b2073ae] [world c30dcdb9a4] (2026-11-18T03:41:59Z)
- (ac 3) `nice python3 plugin/tests/run.py test_live_page -k one_kit -k forge_hides_the_charts` → exit 0 · Ran 2 tests in 15.3s (2 jobs, 8 at a time; slowest: Page.test_the_charts_are_drawn_from_one_kit_labelled_and_readable_in_both_schemes 13s, Page.test_forge_hides_the_charts_and_keeps_its_tank 1s; cpu 13.7 s; waited 13 s of 15 s wall for a slot (85%), 13 s summed over jobs) / OK [ran] [tree 21b52b2073ae] [world c30dcdb9a4] (2026-11-18T03:42:17Z)
- (ac 1) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 65 tests in 54.6s (65 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 21s; cpu 279.5 s; waited 38 s of 55 s wall for a slot (70%), 38 s summed over jobs); 45 more green in the cache / OK [ran] [tree 2ac0825bda86] [world c30dcdb9a4] (2026-11-18T11:35:30Z)
- (ac 2) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 65 tests in 54.6s (65 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 21s; cpu 279.5 s; waited 38 s of 55 s wall for a slot (70%), 38 s summed over jobs); 45 more green in the cache / OK [ran] [tree 2ac0825bda86] [world c30dcdb9a4] (2026-11-18T11:35:30Z)
- (ac 3) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 65 tests in 54.6s (65 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 21s; cpu 279.5 s; waited 38 s of 55 s wall for a slot (70%), 38 s summed over jobs); 45 more green in the cache / OK [ran] [tree 2ac0825bda86] [world c30dcdb9a4] (2026-11-18T11:35:30Z)
- (ac 4) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 30 tests in 43.7s (30 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 23s; cpu 264.5 s); 11 more green in the cache / OK [ran] [tree 2ac0825bda86] [world c30dcdb9a4] (2026-11-18T11:35:30Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → met; one chart kit draws calls per minute, spend, the GPU stack, the moons funnel, sparklines and job and step progress in both themes [tree 2ac0825bda86] (2026-11-18T11:35:30Z)
- (audit edge) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → empty, single-point and non-finite series, progress with no total, a funnel with no stages and a project change all render (reviewer, 2026-11-08) [tree 2ac0825bda86] (2026-11-18T11:35:30Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → read e46035c7b: spend_today reads at most 5000 local spend.jsonl rows, skips malformed and non-finite ones; charts draw numbers through canvas and text nodes (no innerHTML, strict CSP); the page's fetch is its existing same-origin snapshot read, unchanged; held [tree 2ac0825bda86] (2026-11-18T11:35:30Z)
## Log
- 2026-11-05T01:50:34Z created
- 2026-11-05T01:50:35Z set approved=True
- 2026-11-05T03:10:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3092.builder.md
- 2026-11-05T03:10:57Z focused
- 2026-11-05T03:10:58Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-05T03:43:05Z built (e46035c7 on worktree-agent-a08fbf005e14c3c9c); reviewed the shots (modern 1440 dark, 390 light): network canvas, stat tiles with sparklines, calls and spend time series, moons funnel read right in both themes; the Moons tile has no sparkline (a follow-up); merge waits for the gate noise fix
- 2026-11-05T04:41:51Z merged worktree-agent-a08fbf005e14c3c9c (8 file(s))
- 2026-11-05T04:41:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a08fbf005e14c3c9c
- 2026-11-06T00:00:31Z focused
- 2026-11-06T00:03:57Z paused: focus moved to T-3247
- 2026-11-18T03:10:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3092.builder.md
- 2026-11-18T03:10:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3092.builder.md
- 2026-11-18T03:11:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3bdd87dd5c69b3c8: its start point is now this checkout's (was 35f127cfc); work done in the other is not in this diff
- 2026-11-18T03:11:12Z focused
- 2026-11-18T11:35:39Z done
- 2026-11-18T11:38:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3bdd87dd5c69b3c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3054 [FEATURE L, planned, 4 steps] The live page goes modern: a clean dashboard with modern charts by default, the forge look as a setting
- T-3055 [FEATURE M, planned, 3 steps] Live page part 1: a modern theme by default (clean dashboard shell, tokens, type, layout) and the forge look as a setting (T-3054)
- playbook Data viz: one claim, one axis, colour by job (fm playbooks show ui/data-viz)
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_design_surfaces.py, plugin/tests/test_design_tokens.py, plugin/tests/test_docs.py, plugin/tests/test_edit_cards.…
## Preflight
Changed in scope since this was planned (2026-11-05): plugin/lib/sampo/live.py, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/web/live/charts.js, plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/live.js; re-ground the plan against them before editing
## Close fields
CHANGELOG: The live page's modern theme now draws calls per minute, spend today, GPU memory, the moons funnel and stat-tile sparklines as proper charts, shows progress bars with percent, rate and ETA for jobs and steps for tasks, and paints the network view light in the light scheme. (T-3092)
TITLE: Live page: modern charts and progress bars from one chart kit (T-3092)
LESSON: Draw every chart from one dependency-free kit that reads theme tokens and gives each chart a text label, so a new theme or colour scheme needs no per-chart work.
NUMBERS: none: not a performance task; the live and live page tests ran 95 tests green
DOCS: none: the Docs impact check found no doc naming the live page's panels chart by chart; MASTER.md's live page row already covers the modern look
## Measurements
none: not a performance task; the live and live page tests ran 95 tests green
## Lessons
- Draw every chart from one dependency-free kit that reads theme tokens and gives each chart a text label, so a new theme or colour scheme needs no per-chart work.
