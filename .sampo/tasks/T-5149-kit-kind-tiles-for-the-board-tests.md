---
id: T-5149
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-tiles, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py]
depends_on: [T-5147, T-3736, T-3733]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-27T06:59:34Z
parent: T-4327
big_key: k13
big_sig: 10a1e3d6
harness_plan: big
builder_model: haiku
base: 29ccf214cc366e7c0a08736ce35bcd8019671e8b
base_tree: f4e615f18a117f20cab18a7ff407d0983c771868
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T18:26:54Z
plan0_scope: [plugin/cards/_lib/panelkit.py, plugin/cards/panel-tiles, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py]
resume_why: its builder stopped with nothing running in its lane for 35.9 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-27T06:24:50Z]
review_tree: 620cded113b5
ptier: normal
ptier_why: claimed M; 7 files; 470 changed lines; no linked test for plugin/cards/_lib/panelkit.py, plugin/cards/panel-tiles/card.json, plugin/cards/panel-tiles/check.py, 2 left out
verified: strong
builder_returned: 2026-11-27T06:43:15Z
reviewed_tip: d3a7ca0fd9d91f1d59ceb89362fe77168da280e0
accepted_tip: d3a7ca0fd9d91f1d59ceb89362fe77168da280e0
accepted_at: 1795761844.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T06:59:31Z
---
# Kit kind tiles, for the Board TESTS
## Raw request
> Child k13 of T-4327 (The panel kit): Kit kind tiles, for the Board TESTS
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [x] tiles (a tile per item coloured by state, sized to fill the panel, a count of each state above) is a kit kind with schema, sample and a panel-tiles calling card, drawn dark and light in three styles at minimum and default size, with 1 item and with the schema maximum and no tile outside the panel — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/panels.py, plugin/lib/sampo/core.py, plugin/lib/sampo/readme.py, plugin/skills/routing.json, plugin/tests/test_skillroute.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_panel_kinds.py for tiles, then its @kind draw function in panelkit.py, the panel-tiles calling card and tiles added to the KINDS list of test_panels.py
## Resume here
<!-- auto -->
- 2026-11-27T06:37:11Z steps 1/1 done
- git: foreman/T-5149; 4 uncommitted: plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py, plugin/cards/panel-tiles/, plugin/tests/test_panel_kinds.py
- touched since last checkpoint: plugin/cards/_lib/panelkit.py
## Docs impact
none: the kind's brief and calling card panel-tiles document it
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_kinds test_panels 2>&1 | tail -80` → ✗ exit 1 · Ran 102 tests in 302.1s (28 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 18s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 6s; cpu 98.0 s; waited 280 s of 302 s wall for a slot (93%), 2337 s summed over jobs; left free slots to others: a priority run 3 s of 302 s wall); 2 more green in the cache / FAILED (1 classes: test_panels.Render) [ran] [tree 42927551ed1a] [world c30dcdb9a4] (2026-11-27T06:32:08Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_panel_kinds test_panels 2>&1 | tail -25` → exit 0 · Ran 53 tests in 123.3s (24 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 18s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 6s; cpu 86.4 s; waited 100 s of 123 s wall for a slot (81%), 1040 s summed over jobs; left free slots to others: a priority run 38 s of 123 s wall); 51 more green in the cache / OK [ran] [tree 73110c384b1f] [world c30dcdb9a4] (2026-11-27T06:34:22Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_panel_kinds test_panels 2>&1 | tail -25` → exit 0 · Ran 53 tests in 123.3s (24 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 18s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 6s; cpu 86.4 s; waited 100 s of 123 s wall for a slot (81%), 1040 s summed over jobs; left free slots to others: a priority run 38 s of 123 s wall); 51 more green in the cache / OK [ran] [tree 73110c384b1f] [world c30dcdb9a4] (2026-11-27T06:34:22Z)
- (step 1) `python3 plugin/tests/run.py test_panel_kinds test_panels` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 16 at a time; slowest: Motion 0s; cpu 12.6 s); 103 more green in the cache / OK [ran] [tree 73110c384b1f] [world c30dcdb9a4] (2026-11-27T06:34:41Z)
- (audit intent) `sampo:fm-reviewer a372ef15bb2f7cef4` → approve with nits, 1 finding [tree 73110c384b1f] (2026-11-27T06:38:47Z)
- (audit adversary) `sampo:fm-reviewer a372ef15bb2f7cef4` → approve with nits, 0 findings [tree 73110c384b1f] (2026-11-27T06:38:47Z)
- (audit edge) `sampo:fm-reviewer a372ef15bb2f7cef4` → approve with nits, 0 findings [tree 73110c384b1f] (2026-11-27T06:38:47Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_kinds test_panels` → exit 0 · Ran 17 tests in 136.7s (11 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 21s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 6s; cpu 65.4 s; waited 114 s of 137 s wall for a slot (83%), 485 s summed over jobs; left free slots to others: a priority run 4 s of 137 s wall); 87 more green in the cache / OK [ran] [tree b05637d03bc3] [world c30dcdb9a4] (2026-11-27T06:42:02Z)
- (audit intent) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → 2 LOW; declared 640x360 size added to the matrix; label drop below 6 chars filed as T-7199 [tree b05637d03bc3] (2026-11-27T06:42:02Z)
- (audit adversary) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → no findings; destructive sinks in callcards.py cleared by the reviewer [tree b05637d03bc3] (2026-11-27T06:42:02Z)
- (audit edge) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → no new findings; drawing pure and deterministic, items capped at 36, labels at 20 chars [tree b05637d03bc3] (2026-11-27T06:42:02Z)
- (audit intent) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → 2 LOW; declared 640x360 size added to the matrix; label drop below 6 chars filed as T-7199 [tree b05637d03bc3] (2026-11-27T06:42:26Z)
- (audit adversary) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → no findings; destructive sinks in callcards.py cleared by the reviewer [tree b05637d03bc3] (2026-11-27T06:42:26Z)
- (audit edge) `tiles kind: test_panel_kinds 7 OK, test_panels Render OK (tooltip now the label only), evidence step 1 OK; reviewer pass (intent, adversary, edge) read-only, no blocking findings` → no new findings; drawing pure and deterministic, items capped at 36, labels at 20 chars [tree b05637d03bc3] (2026-11-27T06:42:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 620cded113b5] (2026-11-27T06:44:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 620cded113b5] (2026-11-27T06:44:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 620cded113b5] (2026-11-27T06:44:01Z)
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:43Z set depends_on=['T-5147', 'T-3736', 'T-3733']
- 2026-11-25T18:26:42Z lane: ~/.claude/foreman.lanes/T-5149 on foreman/T-5149
- 2026-11-25T18:26:54Z focused
- 2026-11-25T18:26:54Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T18:26:59Z focused
- 2026-11-27T06:39:35Z follow-ups settled: f-1ab53b14 captured T-7200
- 2026-11-27T06:42:31Z affected tests waived: the affected set is 116 of 715 files (36%); a worker may not run sampo check in its lane (T-6441), and sampo run runs the full gates when it merges this lane; the directly linked modules test_panel_ki
- 2026-11-27T06:42:35Z done
- 2026-11-27T06:42:46Z committed d3a7ca0fd (8 files)
- 2026-11-27T06:43:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T06:59:31Z merged foreman/T-5149 in merge train
- 2026-11-27T06:59:34Z lane removed: ~/.claude/foreman.lanes/T-5149
## Follow-ups captured
- [captured T-7200] CLEAN: tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a minimum-size panel the name shows only in the tooltip; decide whether to shrink the label size or keep the drop (reviewer T-5149 intent, LOW) (f-1ab53b14 folded)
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
- a <title> tooltip is a text node the Render word check scans, so it may carry only spec words (label, not label: state); a kind's declared size goes in the test matrix
## Files touched
- plugin/cards/_lib/panelkit.py
- plugin/tests/test_panel_kinds.py
- plugin/cards/panel-tiles/card.json
- plugin/cards/panel-tiles/check.py
- plugin/cards/panel-tiles/gen.py
- plugin/cards/panel-tiles/tests.json
- plugin/tests/test_panels.py
