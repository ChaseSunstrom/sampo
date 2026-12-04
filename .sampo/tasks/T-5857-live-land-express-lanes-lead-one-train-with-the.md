---
id: T-5857
type: PERFORMANCE
tier: M
status: dropped
priority: urgent
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-22T14:13:11Z
updated: 2026-11-22T19:18:44Z
asked: derived
builder_model: haiku
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: c09bd260482f9e516adf63fc8796df018ca8cedc
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-22T14:14:38Z
plan0_scope: [plugin/lib/sampo/train.py]
pilot_for: 2026-11-22T14:37:52Z
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/train.py
lane_stop_tip: d2addad4e34b9afcc29145f196a3f7f78c8c8b60
pilot_kind: resolve
resolves: [merge_conflict@2026-11-22T16:17:50Z, merge_conflict@2026-11-22T18:14:14Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:58:58Z]
builder: 2026-11-22T18:59:03Z
builder_proc: archbox-hardened|pid:[4026531836]|1917135|243432
---
# Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind six express trains tonight)
## Raw request
> Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind six express trains tonight)
## Interpretation
Reading 1: in live mode the express lanes still lead (merged first, so a conflict parks the ordinary lane, never the express one), but the ordinary ready lanes ride in the same train instead of waiting for a train of their own (train.py _land_trains `cut`, ~3397). Tonight every train from 04:57 to 08:06 was an express or --first train (six in a row, each 25-42 min); about 40 ordinary finished lanes (T-5008, T-5133, T-5179, T-5180, T-5378 ...) never trained, because each restart's --first queue held new express lanes. A live train's gate is constant per train (compile smoke, one repo-shape run, one hook bench), so one train for all costs no more. Reading 2: keep express trains separate and add an anti-starvation rule (ordinary lanes join after K express trains or M minutes). Rejected as the default: it still pays one gate per express train and still starves under a steady express stream; kept as the gated-mode behaviour.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Live: an express head and ordinary ready lanes train in one train, express first in merge order; an explicit --batch still caps it — verify with `python3 plugin/tests/run.py test_express_lane -k live_one_train`
- [ ] Gated: an express lane still trains alone — verify with `python3 plugin/tests/run.py test_express_lane -k gated`
## Non-goals
## Approach (options → choice → why)
Complete version: live mode: one train of every ready lane, express first in merge order (FIFO among them, as today), ordinary after in land_key order; an explicit --batch still caps it; gated mode unchanged (an express lane trains alone); the land's log says how many express and ordinary lanes the train carries; tests pin that an ordinary lane trains in the same train as a live express head and that gated stays alone.
1) Live: cut = len(ready) (or asked_batch) whether or not the head is express; express lanes stay first in merge order. Likely outcome: the ordinary pile drains in the next train; one gate per train instead of one per express group. Failure mode: a big train's shape red delays the express lanes by a cull (seconds per tree after T-5853, plus one full confirm run).
2) Anti-starvation: ordinary lanes join an express train once they have waited 2 trains or 60 min. Likely outcome: no starvation, express trains stay small. Failure mode: two gates per cycle remain and the thresholds need tuning.
3) Alternate trains: express, then ordinary, strictly. Likely outcome: bounded wait. Failure mode: a restart loses the alternation and an express lane waits a whole ordinary train.
4) do less: stop marking recovery lanes urgent so fewer express trains form. Likely outcome: fewer express trains. Failure mode: urgent work and the unmerged cap still interact, and real express lanes still starve the rest.
5) use what exists: --batch already caps a live train and T-5444's live branch already cuts len(ready) for an ordinary head; reuse that branch for an express head too (no new knob). Likely outcome: a two-line cut change plus tests. Failure mode: none beyond option 1's, since it is option 1 built from the existing branch.
Choice 1 (80%): live trains already cost the same whatever their size, so one train for all is the cheapest and removes starvation by construction; express keeps its head-of-merge-order priority.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md; past FIXes T-3994, T-4007, T-4029, T-4455, T-4889.
## Execution prompt
## Steps
1. [x] Test first in test_express_lane: live land with 2 express (--first) and 3 ordinary ready lanes runs one train of 5 with the express pair first; with --batch 3 the first train is the 2 express plus 1 ordinary; gated keeps T-5848's gated-alone test green
2. [x] train.py _land_trains: in live mode cut = asked_batch or len(ready) regardless of ready[0] in alone; keep the express-first sort; print the train line with the express and ordinary counts; update T-5726/T-5848 docstrings, MASTER.md train line, CHANGELOG
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_express_lane -k live_one_train 2>&1 | tail -8` → ✗ exit 1 · Ran 2 tests in 83.9s (2 jobs, 16 at a time; slowest: ExpressLand.test_t5857_live_one_train_the_express_pair_leads_the_ordinary_lanes 22s, ExpressLand.test_t5857_live_one_train_an_explicit_batch_still_caps_it 18s; cpu 19.9 s; waited 11 s of 84 s wall for a slot (13%), 11 s summed over jobs) / FAILED (2 classes: test_express_lane.ExpressLand.test_t5857_live_one_train_an_explicit_batch_still_caps_it, test_express_lane.ExpressLand.test_t5857_live_one_train_the_express_pair_leads_the_ordinary_lanes) [ran] [tree 5cca3334936d] [world c30dcdb9a4] (2026-11-22T14:16:52Z)
- (step 1) `python3 plugin/tests/run.py test_express_lane -k live_one_train` → exit 0 · Ran 2 tests in 19.7s (2 jobs, 16 at a time; slowest: ExpressLand.test_t5857_live_one_train_an_explicit_batch_still_caps_it 16s, ExpressLand.test_t5857_live_one_train_the_express_pair_leads_the_ordinary_lanes 16s; cpu 15.0 s) / OK [ran] [tree 7a73dcfac60c] [world c30dcdb9a4] (2026-11-22T14:20:07Z)
- (step 2) `python3 plugin/tests/run.py test_express_lane -k gated` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: ExpressLand 11s; cpu 6.7 s) / OK [ran] [tree 7a73dcfac60c] [world c30dcdb9a4] (2026-11-22T14:20:20Z)
- (audit intent) `read the _land_trains cut and the new log line; test_express_lane -k live_one_train OK (red before), -k gated OK, 20 express tests OK, shape trio OK` → pass: live, an express head leads one train with every ordinary ready lane behind it (express merged first); an explicit --batch still caps it; the train logs how many express and ordinary lanes it carries [tree 7a73dcfac60c] (2026-11-22T14:23:19Z)
- (audit adversary) `checked the ordinary-head live path and the gated path` → pass: an ordinary head still takes len(ready) as before; gated keeps an express lane alone (T-5848's test unchanged) [tree 7a73dcfac60c] (2026-11-22T14:23:19Z)
- (audit edge) `checked a restart's carry, an all-express queue and asked_batch=1` → pass: alone only affects sort and cut; an all-express queue is one train as before; --batch 1 trains the head alone [tree 7a73dcfac60c] (2026-11-22T14:23:19Z)
- (audit operator) `counted tonight's trains` → pass: one gate per cycle instead of one per express group; six express trains in a row starved about 40 ordinary lanes [tree 7a73dcfac60c] (2026-11-22T14:23:20Z)
- (audit maintainer) `read the diff` → pass: one expression plus a separate log line; docstrings and the map line updated [tree 7a73dcfac60c] (2026-11-22T14:23:20Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane -k live_one_train` → exit 0 · Ran 2 tests in 38.1s (2 jobs, 16 at a time; slowest: ExpressLand.test_t5857_live_one_train_an_explicit_batch_still_caps_it 16s, ExpressLand.test_t5857_live_one_train_the_express_pair_leads_the_ordinary_lanes 14s; cpu 15.7 s; waited 20 s of 38 s wall for a slot (53%), 23 s summed over jobs) / OK [ran] [tree b69f08363705] [world c30dcdb9a4] (2026-11-22T14:36:27Z)
- (audit intent) `read the _land_trains cut and the new log line; test_express_lane -k live_one_train OK (red before), -k gated OK, 20 express tests OK, shape trio OK` → pass: live, an express head leads one train with every ordinary ready lane behind it (express merged first); an explicit --batch still caps it; the train logs how many express and ordinary lanes it carries [tree b69f08363705] (2026-11-22T14:38:11Z)
- (audit adversary) `checked the ordinary-head live path and the gated path` → pass: an ordinary head still takes len(ready) as before; gated keeps an express lane alone (T-5848's test unchanged) [tree b69f08363705] (2026-11-22T14:38:11Z)
- (audit edge) `checked a restart's carry, an all-express queue and asked_batch=1` → pass: alone only affects sort and cut; an all-express queue is one train as before; --batch 1 trains the head alone [tree b69f08363705] (2026-11-22T14:38:11Z)
- (audit operator) `counted tonight's trains` → pass: one gate per cycle instead of one per express group; six express trains in a row starved about 40 ordinary lanes [tree b69f08363705] (2026-11-22T14:38:12Z)
- (audit maintainer) `read the diff` → pass: one expression plus a separate log line; docstrings and the map line updated [tree b69f08363705] (2026-11-22T14:38:12Z)
## Log
- 2026-11-22T14:13:11Z created
- 2026-11-22T14:13:54Z set priority=urgent
- 2026-11-22T14:14:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5857.builder.md
- 2026-11-22T14:14:38Z focused
- 2026-11-22T14:14:38Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-22T14:21:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T14:28:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7093d079847abdb5 removed, work kept on worktree-agent-a7093d079847abdb5 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5857.builder.md
- 2026-11-22T14:29:50Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a28e07ec852f2476f: its start point is now this checkout's (was e43bde786); work done in the other is not in this diff
- 2026-11-22T14:29:50Z focused
- 2026-11-22T14:37:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:12:10Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T16:14:53Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T18:14:51Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:54:52Z superseded by T-5932, which ports cdfe90c97 onto current trunk; drop when T-5932 lands
- 2026-11-22T18:58:58Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a28e07ec852f2476f removed, work kept on worktree-agent-a28e07ec852f2476f — recovery 1 of 2: merge conflict
- 2026-11-22T18:59:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5857.builder.md
- 2026-11-22T19:18:44Z dropped: superseded by T-5932, which cherry-picked its cdfe90c97 and resolved it against trunk
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5534 [PERFORMANCE S, dropped, 3 steps] Express lanes at the head of a land train together as one batch, not one train each: six…
- T-5444 [FIX M, planned, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- decision 2026-11-19: [revisited: still holds: train 5 (42 lanes) gated for 6 h at load 26-60 and is merging; train 6 is three trains of 18, 21 and 26 lanes, infra first …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: A live land trains the express lanes and the ordinary ready lanes as one train, express first in merge order, so a steady express stream no longer starves the ordinary lanes; an explicit --batch still caps it and gated mode keeps express lanes alone (T-5857).
TITLE: Live land: express lanes lead one train with the ordinary lanes (T-5857)
LESSON: A live train costs the same gate whatever its size, so priority belongs in the merge order, not in separate trains that starve the rest.
NUMBERS: none: a scheduling rule, pinned by the train-shape tests
DOCS: docs/map/files-lib-6.md (the express-lane line)
