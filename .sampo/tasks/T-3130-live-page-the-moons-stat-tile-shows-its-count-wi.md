---
id: T-3130
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-3092]
source: discovered
created: 2026-11-05T03:43:05Z
updated: 2026-11-19T16:29:24Z
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-18T17:45:03Z
plan0_scope: []
builder_returned: 2026-11-18T18:02:37Z
lane_stop: merged 2026-11-19T12:23:32Z
verified: strong
unproven: [ui-unshot]
lane_verified: fdcffeaf9a83f8e1bf6fb4a9899139b0ae2e20c3
---
# The live page's Moons stat tile gets a sparkline of kept moons like the other tiles
## Raw request
> live page: the Moons stat tile shows its count with no sparkline beside it (the other five tiles have one); give it the kept-moons series
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the Moons tile draws a sparkline of the kept-moons count over the page's history beside its number, from the same chart kit, in both themes — verify with `python3 plugin/tests/run.py test_live_page`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: the Moons tile has a sparkline svg with an aria-label
2. [x] the series and the sparkline
## Resume here
## Docs impact
none: a small visual fix to an existing panel; no documented behaviour changed
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_live_page -k sparkline_moons_too -k readable_in_both_schemes` → ✗ exit 1 · Ran 2 tests in 31.4s (2 jobs, 8 at a time; slowest: Page 12s, Files 0s; cpu 8.5 s) / FAILED (2 classes: test_live_page.Page, test_live_page.Files) [ran] [tree 51b5d70bafb8] [world c30dcdb9a4] (2026-11-18T17:47:05Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 42 tests in 72.1s (31 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 37s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 29s; cpu 235.5 s; waited 61 s of 72 s wall for a slot (85%), 206 s summed over jobs; left free slots to others: a priority run 5 s of 72 s wall) / OK [ran] [tree 1b089f682d24] [world c30dcdb9a4] (2026-11-18T17:49:04Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 42 tests in 77.4s (31 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s, Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 24s; cpu 286.6 s; waited 72 s of 77 s wall for a slot (93%), 275 s summed over jobs; left free slots to others: a priority run 18 s of 77 s wall) / OK [ran] [tree 8a96f8612c26] [world c30dcdb9a4] (2026-11-18T17:56:02Z)
- (audit self) `main thread read the 23-line diff` → the moons series reads stats.moons.pace.kept, else the last funnel stage's kept, through the same sp() push and Charts.spark as the other five tiles (label Moons kept); the modern-only CSS puts the line beside the count and the pace line across; the forge look still hides sparks; the static test loops over all six tiles and the browser probe checks sp-moons shown, labelled, latest dot marked, in dark and light [tree bac72e8f1f1f] (2026-11-18T18:03:08Z)
- (ac 1) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 43 tests in 79.0s (43 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 33s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s; cpu 357.1 s; waited 61 s of 79 s wall for a slot (77%), 248 s summed over jobs); 12 more green in the cache / OK [ran] [tree 90d60a59ecf0] [world c30dcdb9a4] (2026-11-19T12:27:45Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_live_page -k sparkline_moons_too -k readable_in_both_schemes` → exit 0 · Ran 2 tests in 11.7s (2 jobs, 8 at a time; slowest: Page 11s, Files 0s; cpu 10.5 s) / OK [ran] [tree 90d60a59ecf0] [world c30dcdb9a4] (2026-11-19T12:27:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2409a5c33)` → as recorded before the merge, after lane tip 2409a5c33 [tree 90d60a59ecf0] (2026-11-19T12:27:45Z)
## Log
- 2026-11-05T03:43:05Z created
- 2026-11-05T03:43:13Z planned from capture
- 2026-11-05T03:43:13Z set approved=True
- 2026-11-05T03:43:13Z set depends_on=['T-3092']
- 2026-11-05T03:43:13Z blocked: after T-3092 merges (same files)
- 2026-11-18T11:38:23Z reopened: its dependencies are closed
- 2026-11-18T17:44:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3130.builder.md
- 2026-11-18T17:45:03Z focused
- 2026-11-18T17:45:03Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-18T18:02:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:23:32Z merged worktree-agent-a200ead623a947401 in merge train
- 2026-11-19T12:27:57Z done
- 2026-11-19T12:28:01Z committed a77feee91 (1 file)
- 2026-11-19T12:28:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a200ead623a947401
- 2026-11-19T16:29:24Z verified: the full suite is green on 787233b4a, which contains fdcffeaf9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3054 [FEATURE L, done, 4 steps] The live page goes modern: a clean dashboard with modern charts by default, the forge look as a setting — lesson: A review suggestion t…
- T-3092 [FEATURE M, done, 4 steps] Live page part 2: modern charts for every panel (time series, stacked GPU memory, a moons funnel, sparklines, job progress bars) from o…
- T-3122 [FEATURE M, done, 2 steps] Moons yield from 3.2% toward 10,000 kept: a 'go wilder' rewrite of medium-tier moons, cell prompts seeded with the cell's kept wild moo…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The live page's Moons tile draws a sparkline of kept moons beside its count, like the other five counter tiles (T-3130).
TITLE: The live page's Moons tile gets a kept-moons sparkline (T-3130)
LESSON: When one tile in a row of similar tiles has its own layout, check it whenever the shared pattern changes; a test that loops over every tile catches the one left out.
NUMBERS: Counter tiles with a sparkline: 5 of 6 → 6 of 6 (test_every_counter_tile_holds_a_sparkline_moons_too)
DOCS: none: a small visual fix to an existing panel; no documented behaviour changed
## Measurements
Counter tiles with a sparkline: 5 of 6 → 6 of 6 (test_every_counter_tile_holds_a_sparkline_moons_too)
## Lessons
- When one tile in a row of similar tiles has its own layout, check it whenever the shared pattern changes; a test that loops over every tile catches the one left out.
## Plan gaps
- failed first: step 1 failing test: the Moons tile has a sparkline svg with an aria-label
## Files touched
- plugin/tests/test_live_page.py
- plugin/web/live/index.html
- plugin/web/live/live.css
- plugin/web/live/live.js
- .fm-scratch/netshot.py
