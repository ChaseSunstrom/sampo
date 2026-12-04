---
id: T-8266
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/scene.py, site/site.js, research/perf/bench.jsonl, plugin/tests/test_train.py, plugin/tests/test_site_build.py, site/build.py, site/pages.py, demo/readme_figures.py, README.md, demo/figures/, site/style.css, demo/figures/data.json]
depends_on: []
source: user
created: 2026-11-29T23:24:52Z
updated: 2026-12-03T05:14:58Z
asked: derived
batch: [T-2888, T-6887, T-7346]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes -k BuilderChecklist]
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T08:31:29Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/scene.py, site/site.js, research/perf/bench.jsonl]
builder_model: haiku
review_tree: 3c9df0d15856
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T10:07:22Z
changes_asked_tree: 3c9df0d15856
ptier: normal
ptier_why: claimed M; 14 files; 505 changed lines; no linked test for demo/figures/chart-models-dark.svg, demo/figures/chart-models-light.svg, demo/figures/data.json, 8 left out
verified: strong
unproven: [meaning]
pilot_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
pilot_inputs: 1d23029edb2c85f18d8e28ac6b038bfefac568d2ba2a684026929db28b03f05e
pilot_code: 8362c9ca91a0
pilot_ok: [adversary:b00aec9f4d47779b9c0aedd07d3b4ba84723ed88, edge:b00aec9f4d47779b9c0aedd07d3b4ba84723ed88]
pilot_reason: 
recoveries: [run_unfinished@2026-11-30T09:50:36Z]
builder_returned: 2026-11-30T10:05:17Z
returned_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
run_kept: ~/.claude/foreman.lanes/T-8266
resume_why: the lane pilot asked for changes (intent after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: ANDON — T-8266 fix round 1: Models section empty on a fresh clone (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent after 1 fix round (the fix session edited a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked 
pilot_for: 2026-11-30T10:05:17Z
deferred_to: T-8814
deferred_tree: 3c9df0d15856
pilot_done_at: 2026-11-30T14:33:08Z
pilot_exc_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
pilot_exc_tries: 1
pilot_exc_code: 8362c9ca91a0
pilot_exc_at: 2026-11-30T14:33:08Z
pilot_done_for: 2026-11-30T10:05:17Z
pilot_done_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
pilot_outcome: accepted
reviewed_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
accepted_tip: b00aec9f4d47779b9c0aedd07d3b4ba84723ed88
accepted_at: 1796049318.2
lane_stop: merged 2026-11-30T15:23:37Z
---
# Batch: An animated scene on the site and in th…; The non-background _ship() path in trai…; Run the model bench once on …
## Raw request
> T-2888: FEATURE: An animated scene on the site and in the README of every model kind working with Claude inside Sampo: Claude plans and judges, decision models (Kev, Jeff, SelfJev) route and classify, embedders dedupe and recall, rerankers order, small generators fan out ideas and seeds, jarvis's big local models build; each lane lights up as the real flow passes through it, driven by the model bench's real numbers (T-2886); in the illustrated forge's look; a still for reduced motion and the README SVG
> T-6887: The non-background _ship() path in train.py (~3294-3300) still waits up to 1800 s on a running detached ship; join it like the land does (T-6858 follow-up)
> (a follow-up captured on T-6858)
> T-7346: Run the model bench once on this repo so the site's Models section shows numbers: research/models/bench.jsonl does not exist, so the section is still in its empty state (T-2886)
> (a follow-up captured on T-2886)
## Interpretation
Reading 1: do T-2888, T-6887, T-7346 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8266. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2888: An animated scene on the site and in the README of every model kind working with Claude works — verify with `python3 plugin/tests/run.py test_site -k model_scene`
- [x] T-6887: The non-background _ship() path in train.py waits on a running detached ship the way the land does, not up to 1800 s works — verify with `python3 plugin/tests/run.py test_train -k ship`
- [x] T-7346: the model bench has run on this repo, so the site's Models section shows numbers and research/models/bench.jsonl exists works — verify with `python3 plugin/tests/run.py test_site -k models`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the model bench once to produce real numbers, then build the scene and the Models section from them; fails if the bench needs credentials this repo lacks. 2. do less: run the bench and add the still image only, leaving the animated scene (T-2888) open; likely outcome: criterion 1 stays red. 3. build all three with fixture numbers; fails if fixtures are presented as bench results. Choice 1 (60%): the scene is meant to show real numbers, so the bench runs first, and a fixture would pass the check while showing invented data.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_land.py, docs/map/files-lib-6.md; past FIXes T-6768, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] T-2888: An animated scene on the site and in the README of every model kind working with Claude…
2. [x] T-6887: The non-background _ship() path in train.py (~3294-3300) still waits up to 1800 s on a…
3. [x] T-7346: Run the model bench once on this repo so the site's Models section shows numbers:…
## Resume here
<!-- auto -->
- 2026-11-30T08:58:45Z steps 3/3 done
- git: foreman/T-8266; 15 uncommitted: README.md, demo/figures/chart-models-dark.svg, demo/figures/chart-models-light.svg, demo/figures/data.json, demo/readme_figures.py, plugin/lib/sampo/scene.py, plugin/lib/sampo/train.py, plugin/tests/test_site_build.py, plugin/tests/test_train.py, research/gap.jsonl
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 69 tests in 14.1s (17 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 5s, ShipNoWait 3s, Deferred 3s; cpu 23.6 s; waited 9 s of 14 s wall for a slot (64%), 88 s summed over jobs) / OK [ran] [tree 475168ee6eff] [world c30dcdb9a4] (2026-11-30T08:33:44Z)
- (step 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 16 at a time; slowest: ModelBench 0s; cpu 1.3 s) / OK [ran] [tree b24265a80d1f] [world c30dcdb9a4] (2026-11-30T08:35:53Z)
- (step 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 9 tests in 1.6s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.2 s) / OK [ran] [tree 97e9a6f067b3] [world c30dcdb9a4] (2026-11-30T08:40:29Z)
- (step 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 10 tests in 2.1s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.3 s) / OK [ran] [tree 844b9bb91a92] [world c30dcdb9a4] (2026-11-30T09:03:03Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 40.0s (17 jobs, 16 at a time; slowest: ShipNoWait 6s, LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 6s, Deferred 4s; cpu 24.4 s; waited 38 s of 40 s wall for a slot (94%), 242 s summed over jobs) / OK [ran] [tree 844b9bb91a92] [world c30dcdb9a4] (2026-11-30T09:03:44Z)
- (step 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 3 tests in 1.8s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.4 s) / OK [ran] [tree 844b9bb91a92] [world c30dcdb9a4] (2026-11-30T09:03:48Z)
- (step 1) `sampo shot demo/figures/model-scene-light.svg` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 8405b1406f5b] [world c30dcdb9a4] (2026-11-30T09:05:28Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 10 tests in 1.9s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.3 s) / OK [ran] [tree 8405b1406f5b] [world c30dcdb9a4] (2026-11-30T09:06:12Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 33.3s (18 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 5s, ShipNoWait.test_a_land_that_joins_a_running_ship_finishes_without_waiting_for_it 4s, Deferred 3s; cpu 24.9 s; waited 29 s of 33 s wall for a slot (86%), 183 s summed over jobs) / OK [ran] [tree 8405b1406f5b] [world c30dcdb9a4] (2026-11-30T09:06:12Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 3 tests in 1.6s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.4 s) / OK [ran] [tree 8405b1406f5b] [world c30dcdb9a4] (2026-11-30T09:06:12Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge, design). Fixed: scene Kev/Jeff/SelfJev sub-label now says 'decision accuracy' (was unlabelled beside the loo 84.1% in the README); zero-wait inline ship says 'not waiting' not 'waiting up to 0s'; reverted 2 stray research/gap.jsonl rows; regenerated the two scene SVGs with --refresh models. Refuted: SVG root already has role=img and aria-label. bench.jsonl kept gitignored (decision recorded, costly, for the user). Surface: model-scene light and dark rasterised and read; sampo shot on the light scene. Scoped evidence after the last edit: test_site -k model_scene 10 OK; test_train -k ship 70 OK; test_site -k models 3 OK; test_lanepilot_trigger 101 OK. test_lane_train and test_lane_land: 4 map follow-up classes also fail with base train.py (pre-existing; captured on T-5955); ExcuseSitesKnownRed pre-existing. test_lanes -k BuilderChecklist matches no test.` → bench.jsonl gitignored, kept ignored and decided; scene arm labelled [tree 8405b1406f5b] (2026-11-30T09:06:12Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge, design). Fixed: scene Kev/Jeff/SelfJev sub-label now says 'decision accuracy' (was unlabelled beside the loo 84.1% in the README); zero-wait inline ship says 'not waiting' not 'waiting up to 0s'; reverted 2 stray research/gap.jsonl rows; regenerated the two scene SVGs with --refresh models. Refuted: SVG root already has role=img and aria-label. bench.jsonl kept gitignored (decision recorded, costly, for the user). Surface: model-scene light and dark rasterised and read; sampo shot on the light scene. Scoped evidence after the last edit: test_site -k model_scene 10 OK; test_train -k ship 70 OK; test_site -k models 3 OK; test_lanepilot_trigger 101 OK. test_lane_train and test_lane_land: 4 map follow-up classes also fail with base train.py (pre-existing; captured on T-5955); ExcuseSitesKnownRed pre-existing. test_lanes -k BuilderChecklist matches no test.` → 7 destructive sinks unchanged; kill paths refuse non-positive pids [tree 8405b1406f5b] (2026-11-30T09:06:12Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge, design). Fixed: scene Kev/Jeff/SelfJev sub-label now says 'decision accuracy' (was unlabelled beside the loo 84.1% in the README); zero-wait inline ship says 'not waiting' not 'waiting up to 0s'; reverted 2 stray research/gap.jsonl rows; regenerated the two scene SVGs with --refresh models. Refuted: SVG root already has role=img and aria-label. bench.jsonl kept gitignored (decision recorded, costly, for the user). Surface: model-scene light and dark rasterised and read; sampo shot on the light scene. Scoped evidence after the last edit: test_site -k model_scene 10 OK; test_train -k ship 70 OK; test_site -k models 3 OK; test_lanepilot_trigger 101 OK. test_lane_train and test_lane_land: 4 map follow-up classes also fail with base train.py (pre-existing; captured on T-5955); ExcuseSitesKnownRed pre-existing. test_lanes -k BuilderChecklist matches no test.` → zero-wait log fixed; Jeff startswith is an unreproduced lead [tree 8405b1406f5b] (2026-11-30T09:06:12Z)
- (audit design) `one sampo:fm-reviewer pass (intent, adversary, edge, design). Fixed: scene Kev/Jeff/SelfJev sub-label now says 'decision accuracy' (was unlabelled beside the loo 84.1% in the README); zero-wait inline ship says 'not waiting' not 'waiting up to 0s'; reverted 2 stray research/gap.jsonl rows; regenerated the two scene SVGs with --refresh models. Refuted: SVG root already has role=img and aria-label. bench.jsonl kept gitignored (decision recorded, costly, for the user). Surface: model-scene light and dark rasterised and read; sampo shot on the light scene. Scoped evidence after the last edit: test_site -k model_scene 10 OK; test_train -k ship 70 OK; test_site -k models 3 OK; test_lanepilot_trigger 101 OK. test_lane_train and test_lane_land: 4 map follow-up classes also fail with base train.py (pre-existing; captured on T-5955); ExcuseSitesKnownRed pre-existing. test_lanes -k BuilderChecklist matches no test.` → aria-label already present (refuted); rendered both themes, no overlap [tree 8405b1406f5b] (2026-11-30T09:06:12Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 10 tests in 1.5s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.2 s) / OK [ran] [tree 8405b1406f5b1353d16c5a1522fab045e8a6509e] [world c30dcdb9a4] (2026-11-30T09:14:16Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 58.9s (20 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 5s, ShipNoWait.test_a_land_that_joins_a_running_ship_finishes_without_waiting_for_it 3s, Scaled 3s; cpu 24.7 s; waited 56 s of 59 s wall for a slot (96%), 539 s summed over jobs; left free slots to others: a priority run 9 s of 59 s wall) / OK [ran] [tree 8405b1406f5b1353d16c5a1522fab045e8a6509e] [world c30dcdb9a4] (2026-11-30T09:14:16Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 3 tests in 1.9s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.5 s) / OK [ran] [tree 8405b1406f5b1353d16c5a1522fab045e8a6509e] [world c30dcdb9a4] (2026-11-30T09:14:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8405b1406f5b] (2026-11-30T09:15:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8405b1406f5b] (2026-11-30T09:15:49Z)
- (step 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.2 s) / OK [ran] [tree fd74db4de02e] [world c30dcdb9a4] (2026-11-30T09:58:50Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 38.0s (17 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 4s, ShipNoWait 3s, Deferred 3s; cpu 23.6 s; waited 34 s of 38 s wall for a slot (89%), 265 s summed over jobs; left free slots to others: a priority run 16 s of 38 s wall) / OK [ran] [tree fd74db4de02e] [world c30dcdb9a4] (2026-11-30T09:59:29Z)
- (step 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 3 tests in 1.9s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.4 s) / OK [ran] [tree fd74db4de02e] [world c30dcdb9a4] (2026-11-30T09:59:31Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 101 tests in 136.0s (81 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 2s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 53.4 s; waited 115 s of 136 s wall for a slot (84%), 1528 s summed over jobs; left free slots to others: a priority run 27 s of 136 s wall) / OK [ran] [tree fd74db4de02e] [world c30dcdb9a4] (2026-11-30T10:01:49Z)
- (audit intent) `self review of the pilot's round-2 findings (intent MEDIUM x2, LOW x2; edge LOW x1); no new reviewer pass this round: the wait-message fix and the calls gate each have a test that failed first; the headline and the bench-row placement are decided, not changed` → MEDIUM lit-lane gate and the bench file addressed (calls > 0 test; file exists, gitignored by decision); LOW headline and wait default decided; LOW wait message fixed [tree fd74db4de02e] (2026-11-30T10:02:13Z)
- (audit adversary) `self review of the pilot's round-2 findings (intent MEDIUM x2, LOW x2; edge LOW x1); no new reviewer pass this round: the wait-message fix and the calls gate each have a test that failed first; the headline and the bench-row placement are decided, not changed` → a lane with a bare number and zero calls stays dim (tested); unset env wait message no longer says =0 (tested) [tree fd74db4de02e] (2026-11-30T10:02:13Z)
- (audit edge) `self review of the pilot's round-2 findings (intent MEDIUM x2, LOW x2; edge LOW x1); no new reviewer pass this round: the wait-message fix and the calls gate each have a test that failed first; the headline and the bench-row placement are decided, not changed` → unset FOREMAN_LAND_SHIP_WAIT_S prints 'not waiting (unset or 0)', no sleep (tested) [tree fd74db4de02e] (2026-11-30T10:02:13Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 11 tests in 1.7s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.3 s) / OK [ran] [tree f5846205ebb40398b1645246d6d01aaf72afde47] [world c30dcdb9a4] (2026-11-30T10:06:13Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 42.6s (17 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 6s, ShipNoWait 6s, Deferred 4s; cpu 24.1 s; waited 40 s of 43 s wall for a slot (93%), 308 s summed over jobs; left free slots to others: a priority run 6 s of 43 s wall) / OK [ran] [tree f5846205ebb40398b1645246d6d01aaf72afde47] [world c30dcdb9a4] (2026-11-30T10:06:13Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 3 tests in 8.1s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (79%), 7 s summed over jobs) / OK [ran] [tree f5846205ebb40398b1645246d6d01aaf72afde47] [world c30dcdb9a4] (2026-11-30T10:06:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f5846205ebb4] (2026-11-30T10:09:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f5846205ebb4] (2026-11-30T10:09:16Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 11 tests in 92.4s (1 jobs, 16 at a time; slowest: ModelScene 3s; cpu 8.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:19:40Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 148.4s (17 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 38s, Deferred 25s, LandOrder.test_order_the_land_starts_the_verify_after_it_asked_for_the_ship 24s; cpu 29.4 s; waited 138 s of 148 s wall for a slot (93%), 919 s summed over jobs; left free slots to others: a priority run 18 s of 148 s wall) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:19:40Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 4 tests in 25.3s (2 jobs, 16 at a time; slowest: ModelBench 1s, ModelScene 1s; cpu 1.7 s; waited 20 s of 25 s wall for a slot (80%), 40 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T12:19:40Z)
- (audit intent) `fm audit run (findings deferred to T-8814)` → ok [tree 3c9df0d15856] (2026-11-30T12:20:57Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 11 tests in 5.6s (1 jobs, 16 at a time; slowest: ModelScene 1s; cpu 1.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:30:32Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 38.9s (19 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 32s, LandOrder.test_order_an_in_line_ship_ends_before_the_verify_starts 19s, ShipNoWait 17s; cpu 27.3 s; waited 6 s of 39 s wall for a slot (15%), 18 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:30:32Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 4 tests in 12.7s (2 jobs, 16 at a time; slowest: ModelBench 1s, ModelScene 1s; cpu 1.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:30:32Z)
- (audit intent) `fm audit run (findings deferred to T-8814)` → ok [tree 3c9df0d15856] (2026-11-30T14:33:01Z)
- (ac 1) `python3 plugin/tests/run.py test_site -k model_scene` → exit 0 · Ran 11 tests in 2.4s (1 jobs, 16 at a time; slowest: ModelScene 0s; cpu 1.3 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:44Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ship` → exit 0 · Ran 70 tests in 51.6s (19 jobs, 16 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 9s, ShipNoWait 5s, LandOrder.test_order_an_in_line_ship_ends_before_the_verify_starts 5s; cpu 26.0 s; waited 48 s of 52 s wall for a slot (93%), 391 s summed over jobs; left free slots to others: a priority run 10 s of 52 s wall) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:44Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k models` → exit 0 · Ran 4 tests in 2.2s (2 jobs, 16 at a time; slowest: ModelBench 0s, ModelScene 0s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3c9df0d15856] (2026-11-30T14:35:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3c9df0d15856] (2026-11-30T14:35:14Z)
- (audit intent) `fm audit run (findings deferred to T-8814)` → ok [tree 3c9df0d15856] (2026-11-30T14:35:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b00aec9f4d)` → as recorded before the merge, after lane tip b00aec9f4d [tree 3c4656d9b4ee] (2026-11-30T15:24:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b00aec9f4d)` → as recorded before the merge, after lane tip b00aec9f4d [tree 3c4656d9b4ee] (2026-11-30T15:24:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b00aec9f4d)` → as recorded before the merge, after lane tip b00aec9f4d [tree 3c4656d9b4ee] (2026-11-30T15:24:03Z)
## Log
- 2026-11-29T23:24:52Z created
- 2026-11-30T08:31:11Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:31:22Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/scene.py, site/site.js, research/perf/bench.jsonl
- 2026-11-30T08:31:26Z lane: ~/.claude/foreman.lanes/T-8266 on foreman/T-8266
- 2026-11-30T08:31:29Z focused
- 2026-11-30T08:31:29Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T08:33:05Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/scene.py', 'site/site.js', 'research/perf/bench.jsonl', 'plugin/tests/test_train.py', 'plugin/tests/test_site_build.py']
- 2026-11-30T08:33:07Z scope widened: test_train.py holds the T-6887 red test for the inline ship's wait (the land's bound), beside its ShipNoWait tests
- 2026-11-30T08:38:22Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/scene.py', 'site/site.js', 'research/perf/bench.jsonl', 'plugin/tests/test_train.py', 'plugin/tests/test_site_build.py', 'site/build.py', 'site/pages.py', 'demo/readme_figures.py', 'README.md', 'demo/figures/']
- 2026-11-30T08:38:22Z scope widened for T-2888: the scene generator (scene.py), its site embed (build.py, pages.py), its README figure (readme_figures.py, README.md, demo/figures)
- 2026-11-30T08:40:02Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/scene.py', 'site/site.js', 'research/perf/bench.jsonl', 'plugin/tests/test_train.py', 'plugin/tests/test_site_build.py', 'site/build.py', 'site/pages.py', 'demo/readme_figures.py', 'README.md', 'demo/figures/', 'site/style.css', 'demo/figures/data.json']
- 2026-11-30T08:40:02Z scope widened for T-2888: site/style.css (the .model-scene rule), demo/figures/data.json (the models chart's lanes, measured by readme_figures --refresh models)
- 2026-11-30T08:57:41Z NUMBERS: none: the train.py change only bounds the wait on an already-running detached ship (no per-item or throughput path); the wait is the timeout itself, measured by test_train -k ship (69 OK)
- 2026-11-30T09:06:27Z done
- 2026-11-30T09:06:42Z committed 3448e081b2 (14 files)
- 2026-11-30T09:13:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:02:33Z done
- 2026-11-30T10:02:43Z committed b00aec9f4d (5 files)
- 2026-11-30T10:05:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:21:03Z lane pilot: sampo: refused: T-8266 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T14:33:09Z lane pilot: sampo: refused: T-8266 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T15:23:37Z merged foreman/T-8266 in merge train
- 2026-11-30T15:24:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T15:24:19Z done
- 2026-11-30T15:24:19Z land: close commit pending
- 2026-11-30T15:44:19Z land: close committed
- 2026-12-03T05:14:58Z lane removed: ~/.claude/foreman.lanes/T-8266
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-10-31: Standing rule (user steer 2026-10-31): gen 2 builds a model layer, small specialist models wherever a decision, ranking or lookup is the job, backen…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A bench number on a page needs its arm named: two arms of one model read as one number
- none: not stated by the builder
## Files touched
- README.md
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/figures/model-scene-dark.svg
- demo/figures/model-scene-light.svg
- demo/readme_figures.py
- plugin/lib/sampo/scene.py
- plugin/lib/sampo/train.py
- plugin/tests/test_site_build.py
- plugin/tests/test_train.py
- site/build.py
- site/pages.py
- site/style.css
## Measurements
none: not measured by the builder
