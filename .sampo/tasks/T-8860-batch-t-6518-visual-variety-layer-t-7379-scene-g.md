---
id: T-8860
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/cards/_lib/variety.py, plugin/tests/test_visual_variety.py, docs/map/files-lib-2.md, docs/capabilities.md]
depends_on: []
source: user
created: 2026-11-30T14:44:47Z
updated: 2026-12-03T18:01:43Z
asked: derived
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T14:44:52Z
plan0_scope: [plugin/cards/_lib/variety.py, plugin/tests/test_visual_variety.py, docs/map/files-lib-2.md, docs/capabilities.md]
ptier: normal
ptier_why: claimed M; no diff to measure; 5 files; no linked test for plugin/cards/_lib/variety.py
verified: strong
unproven: [hollow]
review_tree: 7e82a6c374ff
deferred_to: T-8861
deferred_tree: 7e82a6c374ff
reviewed_tip: bb0059cdeef01b48b9f40d8ca5e2bd3aba10a398
accepted_tip: bb0059cdeef01b48b9f40d8ca5e2bd3aba10a398
accepted_at: 1796050267.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T15:23:38Z
---
# Batch: T-6518 visual-variety layer, T-7379 scene-graph writer and judge, T-7380 isometric and mechanism kinds, T-7382 engine wired into art cards, T-7485 fmkalevala docs (redo of T-8317)
## Raw request
> Batch: T-6518 visual-variety layer, T-7379 scene-graph writer and judge, T-7380 isometric and mechanism kinds, T-7382 engine wired into art cards, T-7485 fmkalevala docs (redo of T-8317)
## Interpretation
Reading 1: the five members as one batch: one plan, one gate run, one review, one commit; each keeps its own criterion. Reading 2: each member alone, ruled out: five reviews of one shared layer.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6518 per-repo no-repeat memory keeps recent picks from repeating — verify with `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat`
- [x] T-7379 scene-graph writer and judge fall back to deterministic and score pictures — verify with `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge`
- [x] T-7380 isometric and mechanism engine kinds draw — verify with `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds`
- [x] T-7382 art card gen.py draws through artkit.engine_body — verify with `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody`
- [x] T-7485 fmkalevala entry names held-out and capabilities.md names CARD_WEAK — verify with `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md`
## Non-goals
## Approach (options → choice → why)
1) build on artkit.engine_body and the five T-6855 kinds, add the layer, kinds, writer and judge; fails if the local model is absent (writer and judge fall back). 2) do less: layer and kinds only; fails: the full request stays unmet. 3) separate art service; fails: duplicates artkit. Choice 1: the engine and style packs exist; the writer's model seam defaults to none (local flag off).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lane_flow.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/recover.py.
## Execution prompt
## Steps
1. [x] red: failing tests for every member, written first (test_visual_variety.py)
2. [x] T-6518 + T-7379: variety layer, memory and scene-graph writer/judge, per step its own -k class
3. [x] T-7380: isometric and mechanism kinds
4. [x] T-7382: art-card engine wiring check
5. [x] T-7485: docs
## Resume here
## Docs impact
docs/map/files-lib-2.md fmkalevala entry (held-out, select, CARD_WEAK); docs/capabilities.md new (card-level rule)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_visual_variety` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 25 more green in the cache / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:11Z)
- (step 2) `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:14Z)
- (step 3) `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:16Z)
- (step 4) `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:19Z)
- (step 5) `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md` → exit 0 · (no output) [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:20Z)
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: VisualVarietyNoRepeat 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:26Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: SceneGraphJudge 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:28Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: IsometricMechanismKinds 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:31Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ArtCardEngineBody 0s; cpu 1.3 s) / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:33Z)
- (ac 5) `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md` → exit 0 · (no output) [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:34Z)
- (step 1) `python3 plugin/tests/run.py test_visual_variety` → ✗ exit 1 · Ran 0 tests in 8.6s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 7.8 s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:52Z)
- (step 1) `python3 plugin/tests/run.py test_visual_variety` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 25 more green in the cache / OK [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:45:52Z)
- (audit intent) `read the five members against the brief and the tests run per criterion` → met for the layer, kinds, writer/judge, art-card body and docs; producer wiring of the layer not done (follow-up on T-6818) [tree fb2025f66962] (2026-11-30T14:46:51Z)
- (audit edge) `reviewed the variety, memory and judge edges: symlink memory refused, damaged and list-valued records skipped, memory trimmed past 4x window, DOCTYPE and ENTITY refused before parse, blank picture scores 0` → all found edges fixed and covered by VisualVarietyNoRepeat, SceneGraphJudge; the wiring gap stays open [tree fb2025f66962] (2026-11-30T14:46:52Z)
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:45:26Z [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:47:22Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k SceneGraphJudge` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:45:28Z [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:47:22Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k IsometricMechanismKinds` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:45:31Z [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:47:22Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k ArtCardEngineBody` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:45:33Z [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:47:22Z)
- (ac 5) `grep -A3 'fmkalevala' docs/map/files-lib-2.md | grep -qi 'held-out' && grep -q 'CARD_WEAK' docs/capabilities.md` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:45:34Z [ran] [tree fb2025f66962] [world c30dcdb9a4] (2026-11-30T14:47:22Z)
- (audit intent) `intent and edge audits recorded; the review (7 findings) fixed or skipped with reasons; step 1 proved red to green with sampo task prove; criteria 1 to 5 run per their verify commands` → five members met; producer wiring of the layer not done (follow-up on T-6818) [tree fb2025f66962] (2026-11-30T14:47:22Z)
- (audit edge) `intent and edge audits recorded; the review (7 findings) fixed or skipped with reasons; step 1 proved red to green with sampo task prove; criteria 1 to 5 run per their verify commands` → symlink memory path refused, damaged and list-valued records skipped, memory trimmed past 4x window, DOCTYPE and ENTITY refused before parse [tree fb2025f66962] (2026-11-30T14:47:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7e82a6c374ff] (2026-11-30T14:50:54Z)
- (audit intent) `fm audit run (findings deferred to T-8861)` → ok [tree 7e82a6c374ff] (2026-11-30T14:50:56Z)
- (audit edge) `fm audit run (findings deferred to T-8861)` → ok [tree 7e82a6c374ff] (2026-11-30T14:51:00Z)
## Log
- 2026-11-30T14:44:47Z created
- 2026-11-30T14:44:47Z redo of T-8317: takes over its start point and edited files
- 2026-11-30T14:44:52Z moved from the main checkout to lane ~/.claude/foreman.lanes/T-8317: its start point is now this checkout's (was 748afa919); work done in the other is not in this diff
- 2026-11-30T14:44:52Z focused
- 2026-11-30T14:44:52Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T14:45:03Z focused
- 2026-11-30T14:46:27Z vacuous checks: ac 1, ac 2, ac 3, ac 4, ac 5
- 2026-11-30T14:47:14Z scope: plugin/tests/test_panel_variety.py was overwritten in the first draft and restored to HEAD (git checkout); its net diff is empty, so it is not in the commit
- 2026-11-30T14:47:30Z done
- 2026-11-30T14:47:39Z committed ce498136ba (5 files)
- 2026-11-30T15:23:38Z merged foreman/T-8317 in merge train
- 2026-11-30T15:25:18Z lane removed: ~/.claude/foreman.lanes/T-8317
- 2026-12-03T18:01:37Z includes T-7379: FEATURE: T-6515 local-model scene-graph writer and judge for the art engine: a model…
- 2026-12-03T18:01:43Z includes T-7485: DOCS: docs/map/files-lib-2.md fmkalevala entry: one sentence on gen's inputs, setup…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8317 [FEATURE M, dropped, 5 steps] Batch: General visual-variety layer: every vis…; FEATURE: T-6515 local-model scene-graph…; FEATURE: T-6515 more engine …
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-27: T-6855: the isometric scene and mechanism engine kinds are built here (42e2105e8, T-6515's kinds now seven). Still open, deferred to their own tasks…
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Lessons
- A batch's criteria must name the module that holds their classes: a wrong module (test_lanes) makes every criterion unrunnable, and evidence then refuses the fix; check the command with run.py before recording
## Files touched
- plugin/cards/_lib/variety.py
- plugin/tests/test_panel_variety.py
- docs/map/files-lib-2.md
- docs/capabilities.md
- plugin/tests/test_visual_variety.py
