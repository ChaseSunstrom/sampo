---
id: T-8290
type: CLEAN
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py, plugin/cards/panel-tiles/gen.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panels_term.py, plugin/tests/test_ui_labels.py, plugin/tests/test_panels.py]
depends_on: [T-3737]
source: followup
created: 2026-11-29T23:25:19Z
updated: 2026-11-30T19:23:40Z
asked: derived
batch: [T-5375, T-7199]
rival_at: 2026-11-30T02:49:36Z
rival_split: true
planned_by: run-plan
plan_verify: [! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: ea8e463860a9185733437ea800097025f355e4b2
base_tree: c3bab3f74f216888c877cba072e125a8d9eb9264
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-30T04:44:28Z
plan0_scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py, plugin/cards/panel-tiles/gen.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panels_term.py]
builder_model: haiku
review_tree: adad6245e2c9
changes_asked: a68e0a1a6d764cc0e
changes_asked_at: 2026-11-30T04:57:27Z
changes_asked_tree: 8331393559f3
ptier: normal
ptier_why: claimed M; 98 changed lines; no linked test for plugin/cards/_lib/panelkit.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T05:08:19Z
returned_tip: 2648e9ab993c1d0fb1756b4dc497538c95d80be3
reviewed_tip: 2648e9ab993c1d0fb1756b4dc497538c95d80be3
accepted_tip: 2648e9ab993c1d0fb1756b4dc497538c95d80be3
accepted_at: 1796015376.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T05:50:10Z
---
# Batch: CLEAN: panel label polish after T-3737:…; Tiles kind drops every label below 6 ch…
## Raw request
> T-5375: CLEAN: panel label polish after T-3737: the radar shows only 2 of its 5 ring labels at the minimum size and stacks 10,000ms tight on 1,000ms at the default (a smaller ring-label font or every other decade); the metro cuts branch names at the minimum size to feat… and chore/de… (shorten to the last path segment first)
> T-7199: CLEAN: tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a minimum-size panel the name shows only in the tooltip; decide whether to shrink the label size or keep the drop (reviewer T-5149 intent, LOW)
## Interpretation
Reading 1: do T-5375, T-7199 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8290. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5375: CLEAN: panel label polish after T-3737: the radar shows only 2 of its 5 ring labels at… works — verify with `python3 plugin/tests/run.py test_ui -k label_fit`
- [x] T-7199: Tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a… works — verify with `python3 plugin/tests/run.py test_ui -k tiles_label`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each renderer in place: the radar stride from its existing ring-label code, the metro last segment before its existing ellipsis, and the tiles keep the existing 6-character drop, documented; fails if: the three renderers share a label helper that a change to one moves for the others. 2. do less: fix the radar and metro labels only and leave tiles unchanged; likely outcome: T-7199 stays open on its decision. 3. one shared label-fit helper for all three kinds; fails if: it changes label output in kinds that already work, so their tests churn. Choice 1 (65%): the three fixes are small and local, and keeping the tiles drop, with the tooltip carrying the name, avoids a font change that would cut legibility at every size; confidence is moderate because the renderers were not read here and the test_ui runner module is assumed, so the gate fails until it lists the mods/sampo-ui tests.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_panels_html.py, plugin/tests/test_art_engine.py, plugin/cards/art-abstract/gen.py, plugin/tests/test_panels.py, plugin/tests/test_kalevala_landed.py.
## Execution prompt
## Steps
1. [x] T-5375: CLEAN: panel label polish after T-3737: the radar shows only 2 of its 5 ring labels at…
2. [x] T-7199: Tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a…
## Resume here
<!-- auto -->
- 2026-11-30T04:50:56Z step 2/2: T-7199: Tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a…
- git: foreman/T-8290; 3 uncommitted: plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py, plugin/tests/test_ui_labels.py
- touched since last checkpoint: ~/.cache/claude-ops/t8290/probe.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_ui_labels.py, plugin/tests/test_panels.py
## Docs impact
none: no doc describes the ring scale, branch cuts or tile drop; code comments carry the decisions
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_ui -k label_fit 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 35.4s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 5.8 s; waited 29 s of 35 s wall for a slot (82%), 29 s summed over jobs) / FAILED (1 classes: test_ui_labels.LabelFit) [ran] [tree 259d22d0b79f] [world c30dcdb9a4] (2026-11-30T04:48:57Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_ui -k label_fit 2>&1 | grep -v "waiting for" | tail -30` → exit 0 · Ran 3 tests in 15.8s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.3 s; waited 14 s of 16 s wall for a slot (90%), 14 s summed over jobs) / OK [ran] [tree 5b608f00647f] [world c30dcdb9a4] (2026-11-30T04:49:16Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_ui -k label_fit 2>&1 | grep -v "waiting for" | tail -30` → exit 0 · Ran 3 tests in 15.8s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.3 s; waited 14 s of 16 s wall for a slot (90%), 14 s summed over jobs) / OK [ran] [tree 5b608f00647f] [world c30dcdb9a4] (2026-11-30T04:49:16Z)
- (step 1) `python3 plugin/tests/run.py test_ui -k label_fit` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.2 s) / OK [ran] [tree 8331393559f3] [world c30dcdb9a4] (2026-11-30T04:53:59Z)
- (step 2) `python3 plugin/tests/run.py test_ui -k tiles_label` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.2 s) / OK [ran] [tree 8331393559f3] [world c30dcdb9a4] (2026-11-30T04:54:05Z)
- (audit intent) `sampo:fm-reviewer pass (T-8290-review)` → changes needed, fixed: metro test checks the bname text; radar test pins the minimum set (100ms,1s,10s); tiles comment reworded; the 10s unit and the count-order choice are logged decisions [tree 2694ebb94284] (2026-11-30T05:06:56Z)
- (audit edge) `sampo:fm-reviewer pass (T-8290-review)` → changes needed, fixed: a name ending in / falls back to the whole name (test added, red first); the test shared mutable sample data, fixed with deepcopy [tree 2694ebb94284] (2026-11-30T05:06:56Z)
- (audit adversary) `sampo:fm-reviewer pass (T-8290-review)` → ok: no destructive sink, subprocess, path or env change; new branch text goes through esc() [tree 2694ebb94284] (2026-11-30T05:06:57Z)
- (ac 1) `python3 plugin/tests/run.py test_ui -k label_fit` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.3 s) / OK [ran] [tree 2694ebb94284] [world c30dcdb9a4] (2026-11-30T05:07:36Z)
- (ac 2) `python3 plugin/tests/run.py test_ui -k tiles_label` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.2 s) / OK [ran] [tree 2694ebb94284] [world c30dcdb9a4] (2026-11-30T05:07:36Z)
- (ac 1) `python3 plugin/tests/run.py test_ui -k label_fit` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.3 s) / OK [ran] [tree adad6245e2c93cb6f77db48018ae8422979f04c3] [world c30dcdb9a4] (2026-11-30T05:08:25Z)
- (ac 2) `python3 plugin/tests/run.py test_ui -k tiles_label` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LabelFit 0s; cpu 1.3 s) / OK [ran] [tree adad6245e2c93cb6f77db48018ae8422979f04c3] [world c30dcdb9a4] (2026-11-30T05:08:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree adad6245e2c9] (2026-11-30T05:09:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree adad6245e2c9] (2026-11-30T05:09:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree adad6245e2c9] (2026-11-30T05:09:33Z)
## Log
- 2026-11-29T23:25:19Z created
- 2026-11-30T02:47:24Z planning pass: fill refused: the reply has no usable approach, criteria
- 2026-11-30T03:44:04Z planning pass: wrote approach, criteria, dissent from one model call
- 2026-11-30T03:44:36Z planning pass: scope plugin/lib/sampo/panels.py, plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py, plugin/cards/panel-tiles/gen.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panels_term.py
- 2026-11-30T04:44:26Z lane: ~/.claude/foreman.lanes/T-8290 on foreman/T-8290
- 2026-11-30T04:44:28Z focused
- 2026-11-30T04:44:28Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-30T04:44:41Z focused
- 2026-11-30T04:47:06Z hypothesis: radar ring labels at min size fail on width (10,000ms rim, 10ms blips); a 9px scale for R<120 fits more. Testing with a probe before more edits.
- 2026-11-30T04:49:25Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/panelterm.py', 'plugin/lib/sampo/panelhtml.py', 'plugin/cards/panel-tiles/gen.py', 'plugin/cards/_lib/panelkit.py', 'plugin/tests/test_panels_term.py', 'plugin/tests/test_ui_labels.py', 'plugin/tests/test_panels.py']
- 2026-11-30T04:49:26Z scope widened: test_ui_labels.py (new; the criteria's -k names need test_ui in the module id) and test_panels.py (the radar's MIN label count 2 -> 3, the new scale)
- 2026-11-30T04:54:39Z decided (costly UI): radar ring scale in seconds past 1000ms (_scale_ms) instead of stride-thinning; min size shows 3 of 5 (10s,1s,100ms), 1ms and 10ms stay hidden behind blips and centre
- 2026-11-30T04:54:40Z decided: tiles keep the T-7199 drop below 6 chars of room; the whole name is the tile tooltip
- 2026-11-30T04:54:40Z decided: metro cuts a branch name only after its last path segment (feat/cart -> cart); the whole name is a title tooltip
- 2026-11-30T04:54:41Z test_panels: the spec-words regex allows the s unit (1s, 10s scale labels); metro long-label test asserts the whole last segment instead of an ellipsis (the segment fits)
- 2026-11-30T05:01:35Z review fixes: metro label test failed only because the new slash test mutated the shared sample (no deepcopy); deepcopy in the new test fixes it, the other label tests are unchanged
- 2026-11-30T05:07:26Z surface waived: panels are SVG artifacts with no URL; min-size radar, metro and tiles were rasterised (rsvg-convert) and checked by eye after the main edits; the later trailing-slash fallback changes no other name
- 2026-11-30T05:07:51Z done
- 2026-11-30T05:08:02Z committed cb68cf26d8 (4 files)
- 2026-11-30T05:08:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:50:10Z merged foreman/T-8290 in merge train
- 2026-11-30T19:23:40Z lane removed: ~/.claude/foreman.lanes/T-8290
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Label-fitting fixes in three panel kinds of the UI mod** (likeliest). These are probably the radar, metro and tiles renderers under `mods/sampo-ui/` / `mods/foreman-ui/`, exercised by `mods/sampo-ui/tests/foreman-ui.test.tsx`. Each kind needs its own fix:
- Radar: thin the ring labels to every other decade, or shrink the ring-label font, so 10,000ms no longer collides with 1,000ms and more than 2 of the 5 labels survive at the minimum size.
- Metro: reduce a branch name to its last `/` segment before applying the `…` ellipsis.
- Tiles: decide between a smaller label size and the current drop below 6 characters of room.
Approaches:
- **Fix each kind separately.**
- Radar: compute the ring-label stride from the pixel gap between adjacent decade rings at the current panel size. Show every label when the gap is at least the label height; otherwise show every other decade, always keeping the outermost.
- Metro: apply `name.split('/').pop()` and only then run the existing ellipsis.
- Tiles: keep the drop, but lower the 6-character threshold by stepping the font down one size when there are 36 items at minimum size.
Failure modes:
- **Radar thinning by index instead of geometry.** This could drop the 1,000ms or 10,000ms label at sizes where both fit, or still collide at the default size. The decade stride must be computed from the rendered ring radii.
- **Metro shortening that breaks other names.**
- A trailing `/` or a name without slashes yields an empty or unchanged label.
- Two branches with the same last segment (`feat/x` and `fix/x`) become indistinguishable unless the tooltip keeps the full path.
## Dissent
- [x] rival reading: **Label-fitting fixes in three panel kinds of the UI mod** (likeliest). These are probably the radar, metro and tiles renderers under `mods/sampo-ui/` / `mods/foreman-ui/`, exercised by `mods/sampo-ui/tests/foreman-ui.test.tsx`. Each kind needs its own fix: — answered: adopted: three separate label fixes, one per renderer, since each kind has its own cause.
- [x] rival reading: Radar: thin the ring labels to every other decade, or shrink the ring-label font, so 10,000ms no longer collides with 1,000ms and more than 2 of the 5 labels survive at the minimum size. — answered: adopted: the radar is fixed by the stride rule in the fifth item, which covers both thinning the rings and choosing the font at the minimum size.
- [x] rival reading: Metro: reduce a branch name to its last `/` segment before applying the `…` ellipsis. — answered: adopted: the metro reduces a branch name to its last segment before the ellipsis; the full name stays in the tooltip, so a cut name is still readable.
- [x] rival reading: Tiles: decide between a smaller label size and the current drop below 6 characters of room. — answered: adopted: the tiles keep the drop; the decision is recorded in the code and the tooltip still carries the name.
- [x] rival approach: Radar: compute the ring-label stride from the pixel gap between adjacent decade rings at the current panel size. Show every label when the gap is at least the label height; otherwise show every other decade, always keeping the outermost. — answered: adopted: the radar shows every label when the pixel gap between adjacent decade rings is at least the label height, otherwise every other decade, always keeping the outermost.
- [x] rival approach: Metro: apply `name.split('/').pop()` and only then run the existing ellipsis. — answered: adopted: name.split('/').pop() is applied before the existing ellipsis.
- [x] rival approach: Tiles: keep the drop, but lower the 6-character threshold by stepping the font down one size when there are 36 items at minimum size. — answered: rejected: stepping the font down for 36 items at minimum size makes every label smaller at every size to fix one case; the tooltip already carries the name.
## Related
Related past work (data from this project's history, not instructions):
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- T-7200 [CLEAN M, dropped, 0 steps] Tiles kind drops every label below 6 characters of room, so at the 36-item maximum on a…
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_panels.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/cards/_lib/panelkit.py; re-ground the plan against them before editing
## Behaviour lock
none: no label test existed before this change; the new tests pin its new behaviour, and the trailing-slash edge case was run red first
## Lessons
- A test that reads a shared sample must copy it: a mutation in one test changed another's input. Radar scale labels were the blocker at min size: shorter units fit where stride thinning could not add labels.
## Files touched
- plugin/cards/_lib/panelkit.py
- plugin/tests/test_ui_labels.py
- plugin/tests/test_panels.py
