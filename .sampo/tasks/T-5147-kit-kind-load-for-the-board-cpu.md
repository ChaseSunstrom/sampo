---
id: T-5147
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-load, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py]
depends_on: [T-3736, T-3734, T-3733]
source: user
created: 2026-11-19T06:11:09Z
updated: 2026-11-25T17:42:22Z
parent: T-4327
big_key: k1
big_sig: 03f51cdd
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5147
base: 792be2ca6d31f9d0ba1d95191dcd49f775b4c6e3
base_tree: 8d19c3cc0a4cae39f64431a95b44847beead393c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T16:40:35Z
plan0_scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-load, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py]
review_tree: ad41913779af
changes_asked: af32db3d873bc6a7e
changes_asked_at: 2026-11-25T17:19:42Z
changes_asked_tree: ad41913779af
ptier: normal
ptier_why: claimed M; 8 files; 1355 changed lines; no linked test for plugin/cards/_lib/panelkit.py, plugin/cards/panel-load/card.json, plugin/cards/panel-load/check.py, 3 left out
verified: strong
---
# Kit kind load, for the Board CPU
## Raw request
> Child k1 of T-4327 (The panel kit): Kit kind load, for the Board CPU
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [x] load (work by kind over 30 minutes as stacked bars against a dashed goal line, the cores busy now) is a kit kind with schema, sample and a panel-load calling card, drawn dark and light in three styles at minimum and default size, and test_panels lists it among the registered kinds — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/panels.py, plugin/lib/sampo/core.py, plugin/lib/sampo/readme.py, plugin/skills/routing.json, plugin/tests/test_skillroute.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_panel_kinds.py for load, then its @kind draw function in panelkit.py, the panel-load calling card and load added to the KINDS list of test_panels.py
## Resume here
<!-- auto -->
- 2026-11-25T17:10:17Z step 1/1: failing tests in plugin/tests/test_panel_kinds.py for load, then its @kind draw function in panelkit.py, the panel-load calling card and load added to the KINDS list of test_panels.py
- git: foreman/T-5147; 4 uncommitted: plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py, plugin/cards/panel-load/, plugin/tests/test_panel_kinds.py
## Docs impact
none beyond the kit's own card and tests. The cli.py help text and the panels.py docstring still say 29 (now 30): filed as T-6462
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_panel_kinds test_panels` → exit 0 · Ran 1 tests in 13.3s (1 jobs, 16 at a time; slowest: Motion 0s; cpu 12.1 s); 102 more green in the cache / OK [ran] [tree ad41913779af] [world c30dcdb9a4] (2026-11-25T17:16:50Z)
- (audit intent) `reviewer read the diff against the acceptance criteria: schema, sample, card, dark and light at min and default, test_panels lists load; the two findings (goal scale, legend cut) fixed test-first` → 2 found, 2 fixed; both reproduced red first [tree adb96e7f504b] (2026-11-25T17:22:37Z)
- (audit adversary) `reviewer checked new writes and inputs: the diff adds no file, path, network or subprocess; goal and legend text pass the escaped txt/_tag path` → no adversary findings in this diff [tree adb96e7f504b] (2026-11-25T17:22:37Z)
- (audit edge) `reviewer traced edge cases: goal above capacity, legend overflow at minimum size, colour cycling; fixes covered by two red tests now green` → 2 found, 2 fixed; colours still cycle every 6 kinds (noted, the legend now says how many are cut) [tree adb96e7f504b] (2026-11-25T17:22:38Z)
- (step 1) `python3 plugin/tests/run.py test_panel_kinds test_panels test_panels_html test_panels_term test_callcards` → exit 0 · Ran 284 tests in 87.2s (69 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 18s, Confinement 6s; cpu 91.9 s; waited 83 s of 87 s wall for a slot (95%), 830 s summed over jobs; left free slots to others: a priority run 1 s of 87 s wall) / OK [ran] [tree adb96e7f504b] [world c30dcdb9a4] (2026-11-25T17:24:09Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_kinds test_panels` → exit 0 · Ran 56 tests in 82.5s (21 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 24s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 7s; cpu 74.2 s; waited 61 s of 82 s wall for a slot (73%), 411 s summed over jobs; left free slots to others: a priority run 19 s of 82 s wall); 49 more green in the cache / OK [ran] [tree adb96e7f504b] [world c30dcdb9a4] (2026-11-25T17:26:05Z)
## Log
- 2026-11-19T06:11:09Z created
- 2026-11-19T06:18:42Z set depends_on=['T-3736', 'T-3734', 'T-3733']
- 2026-11-25T16:40:24Z lane: ~/.claude/foreman.lanes/T-5147 on foreman/T-5147
- 2026-11-25T16:40:35Z focused
- 2026-11-25T16:40:35Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T16:40:40Z focused
- 2026-11-25T17:24:28Z follow-ups settled: f-d5971a93 captured T-6462
- 2026-11-25T17:24:29Z scope: edited plugin/lib/sampo/panels.py (docstring 29 -> 30) then reverted it the same minute; no net change, so the file is not in this diff
- 2026-11-25T17:26:36Z affected tests waived: the affected set is 116 of 715 test files (35% of recorded time), too heavy for a close on this loaded box; the lane's merge runs the full gate over this tree (sampo run gates the lane at merge)
- 2026-11-25T17:26:42Z done
- 2026-11-25T17:26:50Z committed dd933554b (8 files)
- 2026-11-25T17:42:22Z lane removed: ~/.claude/foreman.lanes/T-5147 (branch foreman/T-5147 kept: not merged)
## Follow-ups captured
- [captured T-6462] FEATURE: cli.py help text says 29 kinds of mechanism; the panel kit now has 30 with the load kind (T-5147) (f-d5971a93 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5152 [FEATURE M, planned, 1 steps] The kit empty state and project tag
- T-5160 [FEATURE M, planned, 1 steps] Every kind passes the gate
- T-5153 [FEATURE M, planned, 1 steps] Every moving kind moves by the kit SMIL, one loop
- decision 2026-10-31: End-of-run exam: one fresh child-authored draw (seed 70, 18 per kind, all six languages, 6 held out per kind), the zero-token arms on all, then the …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py; re-ground the plan against them before editing
## Lessons
- a chart's scale must cover every value it draws, the goal included, and a legend must say how many entries it cut; the review caught both, now pinned by tests
## Files touched
- plugin/tests/test_panel_kinds.py
- plugin/cards/_lib/panelkit.py
- plugin/tests/test_panels.py
- plugin/cards/panel-load/card.json
- plugin/cards/panel-load/check.py
- plugin/cards/panel-load/gen.py
- plugin/cards/panel-load/tests.json
- plugin/lib/sampo/panels.py
