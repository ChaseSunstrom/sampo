---
id: T-8317
type: FEATURE
tier: M
status: dropped
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/cards/_lib/cardkit.py, plugin/lib/sampo/panels.py, plugin/cards/_lib/variety.py, plugin/tests/test_panel_variety.py, docs/map/files-lib-2.md, docs/capabilities.md]
depends_on: []
source: user
created: 2026-11-29T23:25:50Z
updated: 2026-11-30T14:48:36Z
asked: derived
batch: [T-6518, T-7379, T-7380, T-7382, T-7485]
planned_by: run-plan
rival_at: 2026-11-30T08:37:14Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_panel_variety]
lane: ~/.claude/foreman.lanes/T-8317
lane_branch: foreman/T-8317
base: 748afa91963ae8bcd0043d242b67cc509367ac4c
base_tree: d795d37e74e3fd588a6087ea30d140792018ad4b
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T14:32:45Z
plan0_scope: [plugin/cards/_lib/panelkit.py, plugin/cards/_lib/cardkit.py, plugin/lib/sampo/panels.py]
lane_started: 2026-11-30T14:32:49Z
builder_model: haiku
review_tree: adf7db25aee5
changes_asked: ac0f20fda7f2993c5
changes_asked_at: 2026-11-30T14:40:55Z
changes_asked_tree: adf7db25aee5
run_kept: ~/.claude/foreman.lanes/T-8317
---
# Batch: General visual-variety layer: every vis…; FEATURE: T-6515 local-model scene-graph…; FEATURE: T-6515 more engine …
## Raw request
> T-6518: General visual-variety layer: every visual Sampo makes (pages, decks, icons, illustrations, charts, diagrams, logos, README art) draws from the shared style-pack + art engine + judge, with a no-repeat memory of recent picks per repo so outputs never look alike. Part of T-6509
> T-7379: FEATURE: T-6515 local-model scene-graph writer and judge for the art engine: a model picks kind and parameters per subject, a judge scores the picture
> T-7380: FEATURE: T-6515 more engine kinds: isometric scenes and illustrated mechanism drawings, so the engine covers the full kind list in the request (T-6855 ships five)
> T-7382: FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls artkit.engine_body(kind, subject, T) from its subject's data (the engine ships unwired in T-6855)
> (a follow-up captured on T-6855)
> T-7485: DOCS: docs/map/files-lib-2.md fmkalevala entry: one sentence on gen's inputs, setup Held-out scorecard, select card, CARD_WEAK in capabilities.md (T-5037)
> (a follow-up captured on T-5037)
## Interpretation
Reading 1: do T-6518, T-7379, T-7380, T-7382, T-7485 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8317. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6518: General visual-variety layer: every visual Sampo makes (pages, decks, icons,… works — verify with `python3 plugin/tests/run.py test_lanes -k VisualVarietyNoRepeat`
- [ ] T-7379: FEATURE: T-6515 local-model scene-graph writer and judge for the art engine: a model… works — verify with `python3 plugin/tests/run.py test_lanes -k SceneGraphJudge`
- [ ] T-7380: FEATURE: T-6515 more engine kinds: isometric scenes and illustrated mechanism drawings,… works — verify with `python3 plugin/tests/run.py test_lanes -k IsometricMechanismKinds`
- [ ] T-7382: FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls… works — verify with `python3 plugin/tests/run.py test_lanes -k ArtCardEngineBody`
- [ ] T-7485: DOCS: docs/map/files-lib-2.md fmkalevala entry: one sentence on gen's inputs, setup… works — verify with `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md`
- [ ] T-6518: visual-variety no-repeat memory and pick hold (VisualVarietyNoRepeat) — verify with `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build on artkit.engine_body and the five T-6855 kinds; add the shared style-pack no-repeat memory per repo, the isometric and mechanism kinds, a local-model writer and judge, and wire art cards' gen.py to engine_body; fails if: the local model is unavailable on this machine, so the writer and judge fall back and the judge score is unreliable. 2. do less: ship the no-repeat memory (T-6518), the wiring (T-7382) and the docs (T-7485), and defer the writer and judge (T-7379) and the new kinds (T-7380); likely outcome: the full kind list in the request stays unmet. 3. separate art service for visuals outside cards: fails if: it duplicates artkit and the no-repeat memory lives in two places. Choice 1 (55%): the engine and style pack already exist, so the new kinds and wiring extend them; the model-unavailable case gets a failing test written first.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_panels.py, plugin/tests/test_art_engine.py, plugin/cards/art-abstract/gen.py, plugin/cards/art-abstract/card.json.
## Execution prompt
## Steps
1. [x] T-6518: General visual-variety layer: every visual Sampo makes (pages, decks, icons,…
2. [x] T-7379: FEATURE: T-6515 local-model scene-graph writer and judge for the art engine: a model…
3. [x] T-7380: FEATURE: T-6515 more engine kinds: isometric scenes and illustrated mechanism drawings,…
4. [x] T-7382: FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls…
5. [x] T-7485: DOCS: docs/map/files-lib-2.md fmkalevala entry: one sentence on gen's inputs, setup…
## Resume here
<!-- auto -->
- 2026-11-30T14:42:47Z steps 5/5 done
- git: foreman/T-8317; 4 uncommitted: docs/map/files-lib-2.md, docs/capabilities.md, plugin/cards/_lib/variety.py, plugin/tests/test_visual_variety.py
- touched since last checkpoint: plugin/tests/test_panel_variety.py, docs/map/files-lib-2.md, docs/capabilities.md, plugin/cards/_lib/variety.py, plugin/tests/test_visual_variety.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_panel_variety -k VisualVarietyNoRepeat` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: VisualVarietyNoRepeat 0s; cpu 1.2 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:35Z)
- (step 2) `python3 plugin/tests/run.py test_panel_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.3 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:38Z)
- (step 3) `python3 plugin/tests/run.py test_panel_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.3 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:40Z)
- (step 4) `python3 plugin/tests/run.py test_panel_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.3 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:43Z)
- (step 5) `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md && echo docs-ok` → exit 0 · docs-ok [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:43Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_variety -k VisualVarietyNoRepeat` → exit 0 · Ran 8 tests in 1.4s (1 jobs, 16 at a time; slowest: VisualVarietyNoRepeat 0s; cpu 1.2 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:55Z)
- (ac 2) `python3 plugin/tests/run.py test_panel_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.4s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.2 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:37:57Z)
- (ac 3) `python3 plugin/tests/run.py test_panel_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.3 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:38:00Z)
- (ac 4) `python3 plugin/tests/run.py test_panel_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.2 s) / OK [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:38:02Z)
- (ac 5) `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md && echo docs-ok` → exit 0 · docs-ok [ran] [tree adf7db25aee5] [world c30dcdb9a4] (2026-11-30T14:38:03Z)
- (step 1) `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: VisualVarietyNoRepeat 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:18Z)
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: VisualVarietyNoRepeat 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:20Z)
- (step 2) `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:23Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:26Z)
- (step 3) `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:28Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:30Z)
- (step 4) `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:33Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.2 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:42:35Z)
## Log
- 2026-11-29T23:25:50Z created
- 2026-11-30T08:35:01Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T09:38:42Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:56Z planning pass: scope plugin/cards/_lib/panelkit.py, plugin/cards/_lib/cardkit.py, plugin/lib/sampo/panels.py
- 2026-11-30T14:32:42Z lane: ~/.claude/foreman.lanes/T-8317 on foreman/T-8317
- 2026-11-30T14:32:45Z focused
- 2026-11-30T14:32:45Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T14:32:59Z focused
- 2026-11-30T14:34:53Z set scope=['plugin/cards/_lib/panelkit.py', 'plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/panels.py', 'plugin/cards/_lib/variety.py', 'plugin/tests/test_panel_variety.py', 'docs/map/files-lib-2.md', 'docs/capabilities.md']
- 2026-11-30T14:34:55Z scope widened: variety.py (the new visual-variety layer T-6518/T-7379), its test module, and the docs T-7485 names; the planned files alone cannot hold the module
- 2026-11-30T14:44:36Z dropped: criteria 1-4 verify commands name test_lanes, which has none of these classes; evidence refuses a verify edit and criterion removal; recreated with --redo and the right module (test_visual_variety)
- 2026-11-30T14:44:36Z work at drop saved: 836f8662258b (restore: git -C ~/.claude/foreman.lanes/T-8317 restore --source=836f8662258b --worktree -- :/)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Bundle of all five tasks, with T-6518 as the umbrella (likeliest).** Every visual producer routes through one shared path: style-pack, then `artkit` engine, then judge. A per-repo no-repeat memory sits on top, and the three T-6515 follow-ups fill in that path:
- T-7382 wires `artkit.engine_body(kind, subject, T)` into each art card's `gen.py`.
- T-7380 adds the isometric and mechanism-drawing kinds to the engine (T-6855 ships five).
- T-7379 adds a local-model scene-graph writer that picks kind and params, plus a judge that scores the result.
Approaches:
- **Engine first, then wire, then select.**
- **Model-driven selection (T-7379 as the core).** A local model emits a scene graph (kind plus params) for each subject. The engine renders it and the judge scores it; the system rerenders when the score is low or the pick matches a recent memory entry. A deterministic fallback runs when no local mo…
- **Memory as a plain store.** Keep an append-only JSON/JSONL ring buffer of recent `(style_pack, kind, palette, param-hash)` per repo in the repo's `.sampo/` state. Penalize matches at pick time rather than hard-excluding them, so small kind lists never deadlock.
- **Docs separately.** Edit `docs/map/files-lib-2.md` for T-7485 without touching code.
Failure modes:
- **"Never look alike" is checked only on exact pick IDs.** The memory keys on `kind`, but two different kinds with the same palette still look identical. The memory should hash the style-pack and palette or params too, and the judge should compare against recent outputs.
- **Wiring misses some producers.** Only art cards' `gen.py` gets wired, while decks, icons, charts and logos keep their old renderers. The umbrella claim then fails silently. A grep for direct renderer calls outside `artkit` would catch this.
- **Rendering becomes non-deterministic.** The model writer and the memory make output depend on history. That breaks the `fm replay`, `plugin/tests/e2e/roundtrip.py` and `mods/sampo-ui/tests/pictures.test.tsx` snapshots. Seeding and the memory need to be injectable in tests, and there needs to be a …
- **Kind and subject mismatch.** New kinds land without the parameter schema that the T-7379 writer and judge expect. Or `engine_body` gets a kind that `gen.py`'s subject data can't fill, such as a mechanism drawing for a subject with no parts list. The result is blank or broken art that the judge st…
## Dissent
- [x] rival reading: **Bundle of all five tasks, with T-6518 as the umbrella (likeliest).** Every visual producer routes through one shared path: style-pack, then `artkit` engine, then judge. A per-repo no-repeat memory sits on top, and the three T-6515 follow-ups fill in that path: — answered: adopted: Reading 1 is chosen. Every visual producer routes through one shared path (style pack, then artkit engine, then judge), with T-6518 as the umbrella and the T-6515 follow-ups filling that pat…
- [x] rival approach: **Model-driven selection (T-7379 as the core).** A local model emits a scene graph (kind plus params) for each subject. The engine renders it and the judge scores it; the system rerenders when the score is low or the pick matches a recent memory entry. A deterministic fallback runs when no local mo… — answered: adopted: the brief asks a model to pick kind and parameters per subject, with a judge scoring the picture. A deterministic fallback runs when no local model is available, and the fallback is what the…
- [x] rival approach: **Memory as a plain store.** Keep an append-only JSON/JSONL ring buffer of recent `(style_pack, kind, palette, param-hash)` per repo in the repo's `.sampo/` state. Penalize matches at pick time rather than hard-excluding them, so small kind lists never deadlock. — answered: adopted: penalty rather than hard exclusion, because five kinds leave little room for a hard rule and a hard exclusion could empty the list. Rival approach: Memory as a plain store. Keep an append-on…
- [x] rival approach: **Docs separately.** Edit `docs/map/files-lib-2.md` for T-7485 without touching code. — answered: rejected: the batch reading ships the docs with the code in one commit, and T-7485's criterion is checked in the same gate. Rival approach: Docs separately. Edit docs/map/files-lib-2.md for T-7485 wi…
## Related
Related past work (data from this project's history, not instructions):
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- decision 2026-11-27: T-6855: the isometric scene and mechanism engine kinds are built here (42e2105e8, T-6515's kinds now seven). Still open, deferred to their own tasks…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_panels.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panels.py; re-ground the plan against them before editing
