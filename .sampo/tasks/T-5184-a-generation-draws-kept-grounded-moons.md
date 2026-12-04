---
id: T-5184
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/moondraw.py, plugin/lib/fmmoondraw.py, plugin/tests/test_moons_draw.py]
depends_on: [T-5179]
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-25T17:42:24Z
parent: T-4338
big_key: k8
big_sig: 0bcfb0f7
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5184
base: 792be2ca6d31f9d0ba1d95191dcd49f775b4c6e3
base_tree: 8d19c3cc0a4cae39f64431a95b44847beead393c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T16:45:19Z
plan0_scope: [plugin/lib/sampo/moondraw.py, plugin/lib/fmmoondraw.py, plugin/tests/test_moons_draw.py]
review_tree: 9d65adbcc56e
changes_asked: a1067de65910ea66a
changes_asked_at: 2026-11-25T16:55:36Z
changes_asked_tree: 041c35ed11ff
ptier: normal
ptier_why: claimed M; 5 files; 311 changed lines; no linked test for plugin/lib/fmmoondraw.py, plugin/lib/sampo/moondraw.py
verified: strong
unproven: [docs]
---
# A generation draws kept, grounded moons
## Raw request
> Child k8 of T-4338 (Moons at scale): A generation draws kept, grounded moons
## Interpretation
T-4338's Design, the interfaces this child touches:
- interface: moondraw.py: draw(p, gen, n, dry_run) -> up to n kept moons graded new or partial, family leads first, best tier and wildness, user and sampo grids alternating; logs moons_drawn {gen, draws: [{id, block: gen-N}]} under draw_lock(p), a flock on moons/.draw.lock, so moonscale._drawn, promote and later draws all skip them
## Assumptions (confidence)
## Acceptance criteria
- [x] draw returns up to n kept moons graded new or partial, family leads first, best tier and wildness, alternating the user and sampo grids; it logs moons_drawn with block gen-N under draw_lock so a second draw, promote and moonscale._drawn all skip them; a draw completes while another process holds moonscale.store_lock; a built moon is never drawn; a dry run records nothing — verify with `python3 plugin/tests/run.py test_moons_draw`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first on a fixture store with grounding rows
2. [x] moondraw.draw and draw_lock (a flock on moons/.draw.lock), reusing moonscale families and _drawn; no store_lock
## Resume here
<!-- auto -->
- 2026-11-25T16:57:28Z steps 2/2 done
- git: foreman/T-5184; 5 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/fmmoondraw.py, plugin/lib/sampo/moondraw.py, plugin/tests/test_moons_draw.py
- touched since last checkpoint: plugin/lib/fmmoondraw.py, docs/map/files-lib-3.md, MASTER.md, plugin/lib/sampo/moondraw.py, plugin/tests/test_moons_draw.py
## Docs impact
MASTER.md: fmmoondraw bullet (sampo/moondraw.py, draw under the moons/.draw.lock flock); docs/map/files-lib-3.md: fmmoondraw paragraph (draw ordering, logging, draw_lock, ValueError cases, no CLI verb yet)
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_moons_draw 2>&1 | tail -15` → ✗ exit 1 · Ran 13 tests in 15.1s (5 jobs, 16 at a time; slowest: Record 0s, Locks 0s, Pick 0s; cpu 3.8 s) / FAILED (5 classes: test_moons_draw.Record, test_moons_draw.Locks, test_moons_draw.Pick, test_moons_draw.Eligible, test_moons_draw.Runout) [ran] [tree 9e696a470fed] [world c30dcdb9a4] (2026-11-25T16:48:04Z)
- (step 1) `python3 plugin/tests/run.py test_moons_draw` → ✗ exit 1 · Ran 13 tests in 17.1s (5 jobs, 16 at a time; slowest: Record 0s, Eligible 0s, Pick 0s; cpu 12.8 s) / FAILED (5 classes: test_moons_draw.Record, test_moons_draw.Locks, test_moons_draw.Pick, test_moons_draw.Eligible, test_moons_draw.Runout) [ran] [tree 9e696a470fed] [world c30dcdb9a4] (2026-11-25T16:48:23Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_moons_draw test_rename_aliases test_moons_ground 2>&1 | tail -12` → exit 0 · Ran 31 tests in 17.8s (17 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s; cpu 16.5 s; waited 16 s of 18 s wall for a slot (90%), 66 s summed over jobs) / OK [ran] [tree 9d65adbcc56e] [world c30dcdb9a4] (2026-11-25T16:49:49Z)
- (step 2) `python3 plugin/tests/run.py test_moons_draw` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 13 more green in the cache / OK [ran] [tree 9d65adbcc56e] [world c30dcdb9a4] (2026-11-25T16:50:05Z)
- (step 2) `python3 plugin/tests/run.py test_moons_draw test_rename_aliases test_moons_ground` → exit 0 · Ran 18 tests in 75.5s (12 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 32.3 s; waited 55 s of 76 s wall for a slot (73%), 221 s summed over jobs); 13 more green in the cache / OK [ran] [tree 9d65adbcc56e] [world c30dcdb9a4] (2026-11-25T16:51:21Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_moons_draw test_docs test_left_out test_accept_shape test_rename_aliases test_moons_ground 2>&1 | tail -4` → exit 0 · Ran 224 tests in 64.3s (85 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, AcceptShape 5s; cpu 67.1 s; waited 63 s of 64 s wall for a slot (98%), 496 s summed over jobs) / OK [ran] [tree 041c35ed11ff] [world c30dcdb9a4] (2026-11-25T16:54:32Z)
- (step 2) `python3 plugin/tests/run.py test_moons_draw test_docs test_left_out test_accept_shape test_rename_aliases test_moons_ground` → exit 0 · Ran 203 tests in 64.7s (86 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, ShapeBatch.test_the_batch_is_capped 5s; cpu 89.9 s; waited 40 s of 65 s wall for a slot (61%), 330 s summed over jobs); 21 more green in the cache / OK [ran] [tree 041c35ed11ff] [world c30dcdb9a4] (2026-11-25T16:55:39Z)
- (step 1) `python3 plugin/tests/run.py test_moons_draw` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 10.5 s); 13 more green in the cache / OK [ran] [tree 041c35ed11ff] [world c30dcdb9a4] (2026-11-25T16:55:52Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_moons_draw 2>&1 | tail -25` → exit 0 · Ran 14 tests in 6.8s (5 jobs, 16 at a time; slowest: Record 0s, Locks 0s, Pick 0s; cpu 2.3 s; waited 5 s of 7 s wall for a slot (79%), 22 s summed over jobs) / OK [ran] [tree 399e90c2ec77] [world c30dcdb9a4] (2026-11-25T16:56:25Z)
- (audit intent) `sampo:fm-reviewer pass on the audit brief` → 2 findings: 201+ picks cut by the 200-entry ledger cap, dry run created the lock file; both fixed with tests (chunked events, dry run takes no lock). Criteria otherwise met [tree 399e90c2ec77] (2026-11-25T16:56:40Z)
- (audit edge) `sampo:fm-reviewer pass on the audit brief` → promote and draw can both pick one moon: promote taking draw_lock is child k9 of T-4338 (captured as T-6451 note), no draw caller exists yet [tree 399e90c2ec77] (2026-11-25T16:56:40Z)
- (audit adversary) `sampo:fm-reviewer pass on the audit brief` → ok: no subprocess, env, hook or auth surface; lock path comes from moonscale._dir; no untrusted input reaches a sink [tree 399e90c2ec77] (2026-11-25T16:56:41Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_moons_draw test_docs test_left_out test_accept_shape test_rename_aliases test_moons_ground` → exit 0 · Ran 225 tests in 36.9s (93 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, ShapeBatch.test_the_batch_is_capped 4s; cpu 66.9 s; waited 35 s of 37 s wall for a slot (94%), 364 s summed over jobs) / OK [ran] [tree 399e90c2ec77] [world c30dcdb9a4] (2026-11-25T16:57:23Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_moons_draw` → exit 0 · Ran 14 tests in 3.3s (5 jobs, 16 at a time; slowest: Record 0s, Pick 0s, Locks 0s; cpu 2.4 s) / OK [ran] [tree 399e90c2ec77] [world c30dcdb9a4] (2026-11-25T16:57:27Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_draw` → exit 0 · Ran 14 tests in 22.2s (5 jobs, 16 at a time; slowest: Record 0s, Pick 0s, Locks 0s; cpu 18.8 s) / OK [ran] [tree 399e90c2ec77] [world c30dcdb9a4] (2026-11-25T16:59:21Z)
- (audit intent) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → draw returns up to n kept new/partial moons, leads first, best tier then wildest, grids in turn; logs one moons_drawn gen-N event under draw_lock; second draw skips; dry run records nothing; store_lock never taken [tree 399e90c2ec77] (2026-11-25T16:59:21Z)
- (audit edge) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → n=0, negative n refused, pool smaller than n, one grid runs out, moon in no family leads itself, no grounding row never drawn, picks past LEDGER_LIST_CAP chunked (test with cap 1) [tree 399e90c2ec77] (2026-11-25T16:59:21Z)
- (audit adversary) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → a draw completing while the funnel store_lock is held (test); promote vs draw double-pick race NOT covered: deferred to child k9 [tree 399e90c2ec77] (2026-11-25T16:59:21Z)
- (audit intent) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → draw returns up to n kept new/partial moons, leads first, best tier then wildest, grids in turn; logs one moons_drawn gen-N event under draw_lock; second draw skips; dry run records nothing; store_lock never taken [tree 399e90c2ec77] (2026-11-25T17:00:07Z)
- (audit edge) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → n=0, negative n refused, pool smaller than n, one grid runs out, moon in no family leads itself, no grounding row never drawn, picks past LEDGER_LIST_CAP chunked (test with cap 1) [tree 399e90c2ec77] (2026-11-25T17:00:07Z)
- (audit adversary) `sampo:fm-reviewer intent, edge and adversary lenses on the audit brief; the two verified findings fixed (ledger cap chunking, dry run takes no lock) with tests; the promote/draw race deferred to child k9, which makes promote take draw_lock` → a draw completing while the funnel store_lock is held (test); promote vs draw double-pick race NOT covered: deferred to child k9 [tree 399e90c2ec77] (2026-11-25T17:00:07Z)
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-25T16:45:09Z lane: ~/.claude/foreman.lanes/T-5184 on foreman/T-5184
- 2026-11-25T16:45:19Z focused
- 2026-11-25T16:45:19Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T16:45:24Z focused
- 2026-11-25T16:53:03Z scope: docs/map/files-lib-3.md and MASTER.md — the map entries test_docs.MapShards and PluginFiles require for every lib module (fmmoondraw)
- 2026-11-25T16:56:34Z review: ledger cap (201+ picks cut, re-drawn) and dry-run lock file fixed with tests; promote/draw race is child k9 (promote takes draw_lock), not this task
- 2026-11-25T16:56:45Z correction: T-6451 is the reviewer's note on promote's unbounded spent list; the promote/draw race is child k9's (promote takes draw_lock)
- 2026-11-25T17:00:15Z affected tests waived: affected set 2871 s over the 1500 s close limit; the run's merge gates this lane (a7556a15b); targeted tests passed uncached (test_moons_draw 14, plus test_docs, test_left_out, test_accept_shape, test
- 2026-11-25T17:00:36Z done
- 2026-11-25T17:00:44Z committed 2c83337b9 (6 files)
- 2026-11-25T17:42:24Z lane removed: ~/.claude/foreman.lanes/T-5184 (branch foreman/T-5184 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5189 [FEATURE M, planned, 3 steps] The catalogue carries grid, grounding and draw; promote shares the draw lock
- T-5178 [FEATURE M, planned, 3 steps] The moons store reads only what was appended
- T-5183 [PERFORMANCE M, planned, 3 steps] Moon vectors in a compact cache with a bucketed nearest search
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- A ledger list payload is cut at LEDGER_LIST_CAP, so any writer that logs one list per run must chunk it, or the cut picks come back on the next run; a dry run must not take a lock or create a file
## Plan gaps
- failed first: step 1 tests first on a fixture store with grounding rows
## Files touched
- plugin/tests/test_moons_draw.py
- plugin/lib/sampo/moondraw.py
- plugin/lib/fmmoondraw.py
- docs/map/files-lib-3.md
- MASTER.md
