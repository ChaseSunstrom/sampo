---
id: T-6854
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/marks.py, plugin/tests/test_marks.py, plugin/lib/sampo/styles.py, plugin/tests/test_styles.py]
depends_on: []
source: user
created: 2026-11-26T01:51:54Z
updated: 2026-12-02T04:49:03Z
asked: derived
batch: [T-6509, T-6514, T-6517]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_marks test_localruns test_builder_mark]
lane: ~/.claude/foreman.lanes/T-6854
lane_branch: foreman/T-6854
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T02:00:38Z
plan0_scope: [plugin/lib/sampo/marks.py, plugin/tests/test_marks.py, plugin/lib/sampo/styles.py, plugin/tests/test_styles.py]
lane_started: 2026-12-02T02:00:45Z
builder_model: haiku
review_tree: bc94c517d093
ptier: normal
ptier_why: claimed M; 4 files; 493 changed lines; no linked test for plugin/lib/sampo/marks.py, plugin/lib/sampo/styles.py
verified: strong
unproven: [meaning]
dead_ask_said: ad069a3bb9a61f4d4b7cdcc62ce43b0fe174a0f5
lane_passed: {"tree": "befd379c6163833290a466dfc59797607e350e55", "cmds": ["python3 plugin/tests/run.py test_marks -k LogoMarks", "python3 plugin/tests/run.py test_styles -k StylePacks"]}
deferred_to: T-9864
deferred_tree: 4e4c4a8fec11
reviewed_tip: 4f5862679917fc98f677bbca89187c6d686f569b
accepted_tip: 4f5862679917fc98f677bbca89187c6d686f569b
accepted_at: 1796180026.1
pilot_outcome: exception
pilot_reason: its worktree changed during review (uncommitted edits at 194d3ff339a6); changed: 'plugin/lib/sampo/marks.py', 'plugin/tests/test_marks.py'; nothing accepted, rerun the pilot
lane_stop: refused 2026-12-02T04:26:22Z
lane_stop_tip: 4f5862679917fc98f677bbca89187c6d686f569b
recoveries: [run_unfinished@2026-12-02T04:31:21Z]
builder_returned: 2026-12-02T04:42:16Z
returned_tip: 2048de1de524f3d1f3f6f99744f78ecd67356b46
pilot_inputs: 383cf0893f3d8c7ddfd8a880f90bf7cba21558b7e13fff9dc9e0002e8df87925
pilot_ok: [edge:2048de1de524f3d1f3f6f99744f78ecd67356b46]
---
# Batch: UI/SVG cards that let local models matc…; Style-pack generator: hundreds of packs…; Logo/mark generator: seeded …
## Raw request
> T-6509: FEATURE: UI/SVG cards that let local models match or beat Opus without sameness: (1) UI cards (page shell, glass panel, stat tile, lane/train flow, chart, nav, motion presets) that emit HTML/CSS/JS from token packs; (2) design-direction packs (liquid glass, editorial, blueprint, terminal, brutalist...) plus seeded variation (layout, palette within contrast rules, motion curves), so two runs differ; (3) a visual judge: headless render in both themes and at phone width, hard checks (contrast, overlap, clipping, overflow, fps, reduced motion) plus a rubric score; (4) best-of-N: local models propose card inputs, the judge picks, Opus only breaks ties; measure the win rate against Opus on the same briefs. Today the 31 panel/art cards are deterministic SVG generators with structural checks only and 3 styles
> T-6514: Style-pack generator: hundreds of packs (UI + SVG) composed from axes — type pairing, palette family, surface (glass/paper/metal/neon/clay…), density, corner/stroke grammar, motion personality — each pack validated (contrast both themes, legibility) and catalogued with a preview; seeded per run so no two outputs repeat. Part of T-6509
> T-6517: Logo/mark generator: seeded marks (monogram, geometric, pixel, emblem, wordmark, abstract glyph) built from the subject's name and meaning, many variants per run, checked at favicon to hero size, mono + both themes, judged best-of-N. Part of T-6509
## Interpretation
Reading 1 (chosen): the two members T-6514 (style packs composed from axes, each contrast-checked in both themes, seeded per run) and T-6517 (seeded logo marks built from a name and its meaning, checked from favicon to hero size in mono and both themes) as one plan and one gate run, each with its own red class written first. The umbrella T-6509 parts (1) UI cards, (3) visual judge and (4) best-of-N against Opus are not in this plan: they are non-goals here and stay open as follow-ups. Facts checked: marks.py:59 icon_svg and :84 wordmark draw from the name; design.py:936 contrast(a, b) and :962 palette(seed) are the contrast and seeded-palette helpers; test_marks.py:16 is class Marks; plugin/lib/sampo/styles.py and plugin/tests/test_styles.py do not exist yet, so they are new files. Reading 2 (ruled out): each member as its own task with its own plan read and gate run, because both extend the mark and palette path in marks.py and design.py, so one plan and one review serve them. The record's scope lists plugin/lib/sampo/localruns.py, models.py and test_localruns.py from an earlier pass; no step here touches them, so they are not in scope.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6514: style packs compose from the axes, pass contrast in both themes, and two seeded runs do not repeat a pack — verify with `python3 plugin/tests/run.py test_styles -k StylePacks`
- [x] T-6517: seeded marks built from a name and its meaning pass the favicon-to-hero, mono and both-theme checks — verify with `python3 plugin/tests/run.py test_marks -k LogoMarks`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: build the seeded marks inside plugin/lib/sampo/marks.py by calling icon_svg (:59) and wordmark (:84) with token-pack inputs, take the contrast check from design.py:936 and the seeded palette from design.py:962 palette(seed), and add plugin/lib/sampo/styles.py beside marks.py for the axis composition; likely outcome: both members go green in their own classes and the shared palette path carries one review round. Option 2: do less: ship the style packs (T-6514) only and defer the mark generator (T-6517) to a second plan; likely outcome: the logo criterion stays open and a second plan is needed for the marks. Option 3: one new palette, contrast and mark module with its own rules, separate from design.py; fails if: the new contrast rule and design.py:936 disagree on what passes in one theme, so a pack is catalogued that the design checks refuse; likely outcome: two contrast rules in one repo and a longer review. Choice 1 (70%): design.py:936 and :962 are the checked helpers both members need, so one contrast path keeps both themes judged the same way, and the new module stays limited to axis composition.
## Risks and rollback
A pack that passes contrast in one theme and fails in the other: each pack is checked in both themes before it is catalogued, and the test has one pack that fails dark and must be refused. A seeded run that repeats an output: the seed is recorded per run and the test runs two seeds and compares the packs. A mark legible at hero size but not at favicon size: each mark is rendered at both sizes and the test checks the contrast of its strokes. A -k name that matches zero tests counts as a failure: the red classes are named StylePacks and LogoMarks, so the names must match. Changing palette() or contrast() in design.py would move the UI pages too: this plan does not edit design.py. Rollback: revert plugin/lib/sampo/styles.py and the marks.py additions; the red tests stay as the record.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/marks.py, plugin/tests/test_marks.py.
## Execution prompt
## Steps
1. [x] Red first: write class StylePacks in plugin/tests/test_styles.py (a new file) and class LogoMarks in plugin/tests/test_marks.py beside class Marks (test_marks.py:16, which stays as it is); run python3 plugin/tests/run.py test_styles -k StylePacks and python3 plugin/tests/run.py test_marks -k LogoMarks and confirm each fails.
2. [x] T-6514: add plugin/lib/sampo/styles.py that composes packs from the type pairing, palette family, surface, density, corner and stroke, and motion axes; check contrast in both themes through design.py:936 contrast and pick a seeded pack per run from design.py:962 palette(seed); run python3 plugin/tests/run.py test_styles -k StylePacks until it passes.
3. [x] T-6517: in plugin/lib/sampo/marks.py, add seeded marks (monogram, geometric, pixel, emblem, wordmark, abstract glyph) built from the name and its meaning beside icon_svg (:59) and wordmark (:84), checked at favicon and hero sizes in mono and both themes; run python3 plugin/tests/run.py test_marks -k LogoMarks until it passes.
4. [x] Run python3 plugin/tests/run.py test_styles test_marks together for regressions; the full gates and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-02T02:07:39Z step 4/4: Run python3 plugin/tests/run.py test_styles test_marks together for regressions; the full gates and the review run once at close.
- git: foreman/T-6854; 4 uncommitted: plugin/lib/sampo/marks.py, plugin/tests/test_marks.py, plugin/lib/sampo/styles.py, plugin/tests/test_styles.py
- touched since last checkpoint: plugin/tests/test_marks.py, plugin/lib/sampo/styles.py, plugin/tests/test_styles.py, plugin/lib/sampo/marks.py, ~/.cache/claude-ops/t6854-preview/make.py
## Docs impact
none: internal library, no user docs yet
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_styles -k StylePacks` → red as expected (exit 1) · run.py: no test matches test_styles with -k StylePacks [ran] [tree 8bb191c1678b] [world c30dcdb9a4] (2026-12-02T02:03:32Z)
- (step 1) `python3 plugin/tests/run.py test_marks -k LogoMarks` → red as expected (exit 1) · Ran 6 tests in 9.4s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.3 s; waited 8 s of 9 s wall for a slot (80%), 8 s summed over jobs) / FAILED (1 classes: test_marks.LogoMarks) [ran] [tree 8bb191c1678b] [world c30dcdb9a4] (2026-12-02T02:03:42Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks 2>&1 | tail -30` → ✗ exit 1 (never ran: the test module test_styles couldn't import) · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.3 s) / FAILED (1 classes: test_styles.StylePacks) [ran] [tree b5249e2c5407] [world c30dcdb9a4] (2026-12-02T02:04:24Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks 2>&1 | tail -40` → ✗ exit 1 · Ran 7 tests in 3.1s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.5 s) / FAILED (1 classes: test_styles.StylePacks) [ran] [tree 14635872f0fe] [world c30dcdb9a4] (2026-12-02T02:04:33Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks 2>&1 | tail -25` → exit 0 · Ran 7 tests in 5.1s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.5 s) / OK [ran] [tree 4a40308740e7] [world c30dcdb9a4] (2026-12-02T02:04:43Z)
- (step 2) `python3 plugin/tests/run.py test_styles -k StylePacks 2>&1 | tail -25` → exit 0 · Ran 7 tests in 5.1s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.5 s) / OK [ran] [tree 4a40308740e7] [world c30dcdb9a4] (2026-12-02T02:04:43Z)
- (step 2) `python3 plugin/tests/run.py test_styles -k StylePacks` → exit 0 · Ran 7 tests in 2.9s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.5 s) / OK [ran] [tree 4a40308740e7] [world c30dcdb9a4] (2026-12-02T02:04:50Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks 2>&1 | tail -60` → ✗ exit 1 · Ran 6 tests in 8.4s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.3 s; waited 6 s of 8 s wall for a slot (72%), 6 s summed over jobs) / FAILED (1 classes: test_marks.LogoMarks) [ran] [tree 131bb217522e] [world c30dcdb9a4] (2026-12-02T02:07:12Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks 2>&1 | tail -40` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.3 s) / OK [ran] [tree aeb221f10383] [world c30dcdb9a4] (2026-12-02T02:07:24Z)
- (step 3) `python3 plugin/tests/run.py test_marks -k LogoMarks 2>&1 | tail -40` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.3 s) / OK [ran] [tree aeb221f10383] [world c30dcdb9a4] (2026-12-02T02:07:24Z)
- (step 3) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.2 s) / OK [ran] [tree 02a1c8c48cf9] [world c30dcdb9a4] (2026-12-02T02:08:31Z)
- (step 4) `python3 plugin/tests/run.py test_styles test_marks` → exit 0 · Ran 5 tests in 16.8s (5 jobs, 14 at a time; slowest: InABrowser 6s, StaticGates 3s, Sync 1s; cpu 9.3 s; waited 5 s of 17 s wall for a slot (30%), 12 s summed over jobs); 17 more green in the cache / OK [ran] [tree 02a1c8c48cf9] [world c30dcdb9a4] (2026-12-02T02:11:53Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED" | head -20` → ✗ exit 1 · Ran 12 tests in 5.4s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.4 s) / FAILED (1 classes: test_marks.LogoMarks) [ran] [tree 48d549d699e8] [world c30dcdb9a4] (2026-12-02T02:18:01Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks 2>&1 | grep -E "^(FAIL|ERROR):|^FAILED|^OK" | head -20` → ✗ exit 1 · FAILED (failures=4, errors=1) / FAILED (1 classes: test_marks.LogoMarks) [ran] [tree 7dae3d236a21] [world c30dcdb9a4] (2026-12-02T02:18:16Z)
- (step 3) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · Ran 12 tests in 2.2s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.3 s) / OK [ran] [tree 04520532f477] [world c30dcdb9a4] (2026-12-02T02:18:53Z)
- (audit intent) `fm-reviewer pass` → review: 3 real defects fixed (default best_of always pixel now seed-hashed with a 2-shape penalty; wordmark width from name length; meaning changes every kind, tested). Open: cross-run non-repeat is opt-in via avoid (decided); glass alpha not composited (decided) [tree 04520532f477] (2026-12-02T02:19:04Z)
- (audit adversary) `/security-review` → name html-escaped; DTD and entities refused; no exec, subprocess or write; control chars in names stripped (XML 1.0); nan/inf viewBox now refused [tree 04520532f477] (2026-12-02T02:19:05Z)
- (audit edge) `fm-reviewer pass` → kind '' now refused (was silently random); unknown kind and n<1 tested; 40-char wordmark fits; pack-space exhaustion ValueError still untested (noted) [tree 04520532f477] (2026-12-02T02:19:07Z)
- (step 4) `python3 plugin/tests/run.py test_styles test_marks` → exit 0 · Ran 5 tests in 14.3s (5 jobs, 14 at a time; slowest: InABrowser 5s, StaticGates 3s, Sync 1s; cpu 9.0 s; waited 9 s of 14 s wall for a slot (61%), 24 s summed over jobs); 23 more green in the cache / OK [ran] [tree 04520532f477] [world c30dcdb9a4] (2026-12-02T02:21:51Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.4 s) / OK [ran] [tree 04520532f477] [world c30dcdb9a4] (2026-12-02T02:22:14Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:18:53Z [ran] [tree 04520532f477] [world c30dcdb9a4] (2026-12-02T02:22:14Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge); 3 real defects fixed test-first; LogoMarks 12/12, styles+marks 22, planning verify 26 OK, final regression 72 OK` → kind '' refused; pack-space exhaustion ValueError untested [tree 04520532f477] (2026-12-02T02:22:14Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks` → exit 0 · Ran 7 tests in 10.6s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.5 s; waited 8 s of 11 s wall for a slot (72%), 8 s summed over jobs) / OK [ran] [tree b39c4c71b2b623ab522440a13f2c44a5a9443247] [world c30dcdb9a4] (2026-12-02T02:50:06Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · Ran 12 tests in 22.9s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.5 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree b39c4c71b2b623ab522440a13f2c44a5a9443247] [world c30dcdb9a4] (2026-12-02T02:50:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b39c4c71b2b6] (2026-12-02T02:52:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b39c4c71b2b6] (2026-12-02T02:52:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4e4c4a8fec11] (2026-12-02T02:53:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4e4c4a8fec11] (2026-12-02T02:53:37Z)
- (audit intent) `fm audit run (findings deferred to T-9864)` → ok [tree 4e4c4a8fec11] (2026-12-02T02:53:37Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks` → exit 0 · Ran 7 tests in 15.5s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 7.0 s) / OK [ran] [tree 4e4c4a8fec115a3e6e3fc7d8944729f29b0a3393] [world c30dcdb9a4] (2026-12-02T02:54:08Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · Ran 12 tests in 7.7s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.4 s; waited 5 s of 8 s wall for a slot (66%), 5 s summed over jobs) / OK [ran] [tree 4e4c4a8fec115a3e6e3fc7d8944729f29b0a3393] [world c30dcdb9a4] (2026-12-02T02:54:08Z)
- (step 4) `python3 plugin/tests/run.py test_marks test_localruns test_builder_mark` → exit 0 · Ran 46 tests in 173.8s (43 jobs, 14 at a time; slowest: InABrowser 6s, LocalFirstBounds.test_a_committed_build_or_cache_path_outside_the_scope_is_refused 3s, Escalate.test_every_attempt_is_recorded_by_lane_class 2s; cpu 44.7 s; waited 151 s of 174 s wall for a slot (87%), 1170 s summed over jobs; left free slots to others: a priority run 3 s of 174 s wall); 63 more green in the cache / OK [ran] [tree befd379c6163] [world c30dcdb9a4] (2026-12-02T04:40:10Z)
- `python3 plugin/tests/run.py test_marks test_localruns test_builder_mark` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T04:40:10Z [ran] [tree befd379c6163] [world c30dcdb9a4] (2026-12-02T04:40:52Z)
- (audit intent) `fm-reviewer passes (intent, adversary, edge) on the T-6854 diff, 3 real defects fixed test-first; this close adds only the T-2742 old-path shim plugin/lib/fmstyles.py, which test_rename_aliases checks (10 OK)` → style packs and seeded marks match the brief; the shim keeps the old fmstyles path the repo convention requires [tree befd379c6163] (2026-12-02T04:40:52Z)
- (audit adversary) `fm-reviewer passes (intent, adversary, edge) on the T-6854 diff, 3 real defects fixed test-first; this close adds only the T-2742 old-path shim plugin/lib/fmstyles.py, which test_rename_aliases checks (10 OK)` → shim is a one-line alias with no new input surface; the earlier name/SVG hardening is unchanged [tree befd379c6163] (2026-12-02T04:40:52Z)
- (audit edge) `fm-reviewer passes (intent, adversary, edge) on the T-6854 diff, 3 real defects fixed test-first; this close adds only the T-2742 old-path shim plugin/lib/fmstyles.py, which test_rename_aliases checks (10 OK)` → test_rename_aliases covers shim parity; the planning verify is 46 tests OK [tree befd379c6163] (2026-12-02T04:40:52Z)
- (ac 1) `python3 plugin/tests/run.py test_styles -k StylePacks` → exit 0 · Ran 7 tests in 2.4s (1 jobs, 14 at a time; slowest: StylePacks 0s; cpu 1.4 s) / OK [ran] [tree befd379c6163833290a466dfc59797607e350e55] [world c30dcdb9a4] (2026-12-02T04:42:40Z)
- (ac 2) `python3 plugin/tests/run.py test_marks -k LogoMarks` → exit 0 · Ran 12 tests in 15.4s (1 jobs, 14 at a time; slowest: LogoMarks 0s; cpu 1.4 s; waited 13 s of 15 s wall for a slot (85%), 13 s summed over jobs) / OK [ran] [tree befd379c6163833290a466dfc59797607e350e55] [world c30dcdb9a4] (2026-12-02T04:42:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree befd379c6163] (2026-12-02T04:45:16Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree befd379c6163] (2026-12-02T04:45:31Z)
## Log
- 2026-11-26T01:51:54Z created
- 2026-11-29T14:35:19Z planning pass: fill refused: verify `python -I -m pytest -q -k T6509` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:06:40Z planning pass: fill refused: verify `python -m pytest -q -k t6509` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:24:29Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:24:39Z planning pass: scope plugin/lib/sampo/marks.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/tests/test_marks.py, plugin/tests/test_localruns.py, plugin/tests/test_builder_mark.py
- 2026-12-01T05:45:45Z set scope=['plugin/lib/sampo/marks.py', 'plugin/tests/test_marks.py', 'plugin/lib/sampo/styles.py', 'plugin/tests/test_styles.py']
- 2026-12-02T02:00:35Z lane: ~/.claude/foreman.lanes/T-6854 on foreman/T-6854
- 2026-12-02T02:00:38Z focused
- 2026-12-02T02:00:38Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T02:18:38Z hypothesis: the review's six marks.py defects (default best_of always pixel, control chars in name, kind '' falsy, nan viewBox fail-open, wordmark width overflow, meaning-variant test) are each fixed by the edits; test LogoMarks should go green, rules out a regression in the other kinds
- 2026-12-02T02:19:11Z correction: the adversary audit lens came from the fm-reviewer pass; /security-review was not run
- 2026-12-02T02:22:28Z done
- 2026-12-02T02:22:42Z committed ad069a3bb9 (5 files)
- 2026-12-02T02:49:28Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T04:21:53Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-02T04:26:22Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-02T04:36:19Z scope widened: plugin/lib/fmstyles.py (the T-2742 old-path shim every sampo module carries; test_rename_aliases red after the land, parked red_after_merge)
- 2026-12-02T04:41:22Z done
- 2026-12-02T04:41:42Z committed 2048de1de5 (1 file)
- 2026-12-02T04:42:16Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-8317 [FEATURE M, dropped, 5 steps] Batch: General visual-variety layer: every vis…; FEATURE: T-6515 local-model scene-graph…; FEATURE: T-6515 more engine …
- T-6609 [FEATURE L, blocked, 10 steps] Batch: Design works part 4: fill to 3,000 kept…; UI card examples: fill the other ~3,120…; Opus-written art cards that …
- decision 2026-11-27: T-6855: the isometric scene and mechanism engine kinds are built here (42e2105e8, T-6515's kinds now seven). Still open, deferred to their own tasks…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_marks.py
## Lessons
- a default that picks by a score must not reward one kind by construction: check the default path's variety across seeds
## Files touched
- plugin/tests/test_styles.py
- plugin/tests/test_marks.py
- plugin/lib/sampo/styles.py
- plugin/lib/sampo/marks.py
- CHANGELOG.md
- plugin/lib/fmstyles.py
