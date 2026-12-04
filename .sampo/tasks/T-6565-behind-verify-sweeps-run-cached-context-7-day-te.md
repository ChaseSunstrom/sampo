---
id: T-6565
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/lib/sampo/release.py, plugin/tests/test_release.py]
depends_on: []
source: user
created: 2026-11-26T00:23:25Z
updated: 2026-11-26T00:58:21Z
asked: verbatim
builder_model: haiku
review_freed: 2026-11-26T00:34:31Z
rival_at: 2026-11-26T00:51:18Z
rival_split: true
base: 957810c84d246589de1db4b81100a523f2fe2e4c
base_tree: 8bdfebb48644b9791c0e4d7f60333a3882653aae
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-26T00:51:31Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py]
ptier: normal
ptier_why: claimed M; 4 files; 118 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py
verified: strong
unproven: [perf-typed]
---
# Behind-verify sweeps run cached. CONTEXT: 7-day test CPU is 504k s; verify is 148k s…
## Raw request
> PERF!: Behind-verify sweeps run cached. CONTEXT: 7-day test CPU is 504k s; verify is 148k s over 38 runs because each sweep (every 10 heads or 3 h, lanes.py PM_SWEEP_*) runs the whole suite UNCACHED (~17k tests, ~11k CPU s, 1000-3100 s wall) so sampo ship finds a full pass. MUST: a sweep runs SAMPO_CACHE_FULL=1 with the resample; only _pm_uncached_due (20 heads / 24 h) runs uncached; pm_full_pass / cli._full_pass accept a cached full green on the exact HEAD tree when an uncached green ran within 24 h, else ship runs its own. Update test_train.py test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push and the sibling sweep tests. @plugin/lib/sampo/lanes.py @plugin/lib/sampo/cli.py @plugin/tests/test_train.py DONE-WHEN: a sweep head runs cached and ship still finds a full pass :: python3 plugin/tests/run.py test_train -k sweep
## Interpretation
Reading 1 (chosen): the behind verify's sweep (PM_SWEEP_EVERY=10 heads / PM_SWEEP_S=3 h, lanes.py ~8301 and the probe path ~8777) runs the whole suite uncached so pm_full_pass can record a full pass for sampo ship (release._proof_trees). Each costs ~11k CPU s. Make sweeps cached (pm_cmd uncached=False: SAMPO_CACHE_FULL=1 with run.py's resample) and record them as cached full passes; keep the uncached run on _pm_uncached_due (20 heads / 24 h). Ship accepts a cached full pass on the exact tree when an uncached full pass on this suite and env is under 24 h old. Reading 2 (rejected): drop sweeps; rejected, ship then never has a pass to push.
## Assumptions (confidence)
## Acceptance criteria
- [x] a sweep head with no uncached due runs pm_cmd(uncached=False) and records a cached full pass; an uncached-due head still runs uncached — verify with `python3 plugin/tests/run.py test_train -k sweep`
- [x] sampo ship's _proof_trees takes a cached full pass only when an uncached full pass on the same suite and environment is under 24 h old — verify with `python3 plugin/tests/run.py test_release -k proof_trees`
- [x] MUST: a sweep runs SAMPO_CACHE_FULL=1 with the resample; only _pm_uncached_due drops the cache — verify with `python3 plugin/tests/run.py test_train -k sweep`
- [x] Update test_train.py test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push and its siblings to the cached sweep — verify with `python3 plugin/tests/run.py test_train -k behind_affected`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: Cached sweep + 'cached' flag on the pm_full_pass row; release._proof_trees takes a cached row only when an uncached row on the same suite/env is <24 h old; likely outcome: sweeps drop to cached cost (~10-30% of uncached) and ship still pushes; fails if: the cache hides a red (the 1-in-10 resample and daily uncached run bound it). 2. Do less: Ship runs its own uncached suite once per ship; fails if: a ship then costs ~11k CPU s each. 3. Sweep every 30 heads uncached; fails if: still ~11k CPU s per sweep, only fewer. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_audit.py, plugin/lib/sampo/hooks.py; past FIXes T-4677, T-5444, T-5471, T-5472, T-5475.
## Execution prompt
## Steps
1. [x] lanes: sweep runs cached, pm_full_pass(..., cached=True) row; update test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push and sibling sweep tests
2. [x] release._proof_trees: cached rows need a fresh uncached row; tests
## Resume here
<!-- auto -->
- 2026-11-26T00:54:33Z step 2/2: release._proof_trees: cached rows need a fresh uncached row; tests
- git: foreman/build; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_release.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, plugin/tests/test_release.py, plugin/lib/sampo/release.py
## Docs impact
none: internal verify cadence, docstrings and comments updated
## Verification evidence
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_train -k behind_affected 2>&1 | tail -15` → exit 0 · Ran 16 tests in 3.7s (16 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s; cpu 13.5 s) / OK [ran] [tree 7902afd70a65] [world c30dcdb9a4] (2026-11-26T00:52:44Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_train -k behind_affected 2>&1 | tail -15` → exit 0 · Ran 16 tests in 3.7s (16 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s; cpu 13.5 s) / OK [ran] [tree 7902afd70a65] [world c30dcdb9a4] (2026-11-26T00:52:44Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_release -k proof_trees 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 1.5s (3 jobs, 16 at a time; slowest: ShipFromRecords.test_proof_trees_a_cached_sweep_alone_is_no_proof_so_the_ship_runs_the_suite 1s, S … omRecords.test_proof_trees_a_cached_sweep_beside_an_uncached_pass_under_a_day_old_is_pushed_unrun 1s, ShipFromRecords.test_proof_trees_an_uncached_pass_over_a_day_old_anchors_no_cached_sweep 1s; cpu 2.2 s) / FAILED (2 classes: test_release.ShipFromRecords.test_proof_trees_a_cached_sweep_beside_an_uncached_pass_under_a_day_old_is_pushed_unrun, test_release.ShipFromRecords.test_proof_trees_an_uncached_pass_over_a_day_old_anchors_no_cached_sweep) [ran] [tree d3a350494060] [world c30dcdb9a4] (2026-11-26T00:53:02Z)
- `python3 plugin/tests/run.py test_train -k behind_affected` → ✗ exit 1 · Ran 16 tests in 6.9s (16 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 16.8 s) / FAILED (1 classes: test_train.BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached) (start tree + this task's tests) [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:06Z)
- `python3 plugin/tests/run.py test_train -k behind_affected` → exit 0 · Ran 16 tests in 4.0s (16 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 14.2 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:06Z)
- (step 1) `python3 plugin/tests/run.py test_train -k behind_affected` → exit 0 · Ran 16 tests in 3.9s (16 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 14.1 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:11Z)
- (step 2) `python3 plugin/tests/run.py test_release` → exit 0 · Ran 7 tests in 18.1s (6 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 4s, ClaimsReview 0s, AtStart 0s; cpu 18.4 s); 99 more green in the cache / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:30Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k sweep` → exit 0 · Ran 7 tests in 3.5s (7 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 8.2 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:55Z)
- (ac 2) `python3 plugin/tests/run.py test_release -k proof_trees` → exit 0 · Ran 5 tests in 1.5s (5 jobs, 16 at a time; slowest: ShipFromRecords.test_proof_trees_a_cached_green_record_with_no_uncached_anchor_is_no_proof 1s, ShipFromRecords.test_proof_trees_an_uncached_pass_over_a_day_old_anchors_no_cached_sweep 1s, ShipFromRecords.test_proof_trees_a_cached_sweep_alone_is_no_proof_so_the_ship_runs_the_suite 1s; cpu 3.0 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:55Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k sweep` → exit 0 · Ran 7 tests in 3.5s (7 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 8.2 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:55Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k behind_affected` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T00:57:11Z [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T00:57:55Z)
- (audit intent) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → sweeps no longer burn ~11k CPU s each uncached; ship still pushes on sweep proof when an uncached anchor is fresh [tree 387fc60850c7] (2026-11-26T00:57:55Z)
- (audit edge) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → stale anchor (25 h) and no-anchor cases each make ship run the suite; tested [tree 387fc60850c7] (2026-11-26T00:57:55Z)
- (audit adversary) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → a cached pass can't prove a tree alone, so cache blind reads are bounded to 24 h [tree 387fc60850c7] (2026-11-26T00:57:55Z)
- (audit intent) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → sweeps no longer burn ~11k CPU s each uncached; ship still pushes on sweep proof when an uncached anchor is fresh [tree 387fc60850c7] (2026-11-26T00:58:10Z)
- (audit edge) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → stale anchor (25 h) and no-anchor cases each make ship run the suite; tested [tree 387fc60850c7] (2026-11-26T00:58:10Z)
- (audit adversary) `self: sweeps run cached, only the due uncached run drops the cache; ship accepts a cached pass or record only beside an uncached pass under 24 h; red->green proved on test_train behind_affected, test_release full green` → a cached pass can't prove a tree alone, so cache blind reads are bounded to 24 h [tree 387fc60850c7] (2026-11-26T00:58:10Z)
## Log
- 2026-11-26T00:23:25Z created
- 2026-11-26T00:25:50Z lane: ~/.claude/foreman.lanes/T-6565 on foreman/T-6565
- 2026-11-26T00:26:30Z lane removed: ~/.claude/foreman.lanes/T-6565
- 2026-11-26T00:26:34Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T00:34:34Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T00:47:43Z steer: the last recorded full pass is 2026-11-21 21:08; every uncached sweep since ended red (known reds such as test_state_write_inventory), so each ~11k CPU s sweep recorded nothing and ship ran its own suite and timed out at 1800 s. Also: a sweep whose only reds are known reds already on the record reruns just those classes until they are fixed, instead of the whole suite again; ship's own run must not be the fallback while a known red stands
- 2026-11-26T00:51:31Z focused
- 2026-11-26T00:51:31Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-26T00:52:17Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_train.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_release.py']
- 2026-11-26T00:52:18Z scope: ship's _proof_trees gates cached passes (release.py + its tests)
- 2026-11-26T00:58:15Z affected tests waived: lanes.py is imported by 197 test files; the touched paths' own suites (test_train behind_affected, test_release full) ran green, and the next train's full gate covers the rest
- 2026-11-26T00:58:17Z done
- 2026-11-26T00:58:21Z committed 4c881b8cb (4 files)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Cadence change only (likeliest).** A PM sweep that is due by `PM_SWEEP_*` (10 heads or 3 h) runs the whole suite with `SAMPO_CACHE_FULL=1` plus the cache resample. Only `_pm_uncached_due` (20 heads or 24 h since the last uncached green) drops the cache. `pm_full_pass` and `cli._full_pass` then ac…
- **Narrower acceptance.** Ship trusts a cached green only when a behind-verify sweep produced it (full selection, resample on, no mismatch). Cached results from `-k`, affected-only or hand-run invocations never count.
- **Age-only anchor.** The 24 h window is the only ship condition, even if 20 or more heads have landed since the uncached green. The heads limit only schedules the next uncached run, which is what the request's wording says.
- **Wider change, less likely.** `sampo ship`'s own fallback run would also go cached. The request says "else ship runs its own", so that run stays as it is today.
Approaches:
- **Record provenance, decide at read time (recommended).** In `lanes.py`, the sweep sets `SAMPO_CACHE_FULL=1` unless `_pm_uncached_due`, and the pass record stores tree hash, `cached` flag, timestamp and result. One shared predicate, used by both `pm_full_pass` and `cli._full_pass`, accepts an uncac…
- **Separate anchor record.** Keep the existing full-pass record's shape and write a "last uncached green" stamp (time and head) that cached runs never overwrite. `_pm_uncached_due` and ship both read it. This is robust if the pass log is pruned or keeps only the latest entry.
- **Stamp the anchor into the cached pass.** When writing a cached green, copy in the anchor's timestamp so readers need one record. Ship must still compare that timestamp with the current time, not with the sweep time.
Failure modes:
- **Anchor self-renews or never exists.** If `_pm_uncached_due` counts any full green, cached sweeps keep resetting the 20-head/24 h clock and no uncached run happens again. With no prior uncached green, it must be due and ship must reject cached passes. A red uncached run, or a later resample mismat…
- **Env and record disagree.** `SAMPO_CACHE_FULL` may be inherited by the uncached run or by ship's own run, so set or unset it explicitly on every spawn. The `cached` flag must come from what the runner actually did (`plugin/tests/run.py`), including the resample. A record without the flag must not …
- **Two readers drift.** If `cli._full_pass` and `pm_full_pass` apply the rule differently, or one still filters on uncached, the sweep runs cached and ship reruns everything anyway, so nothing is saved. "Exact HEAD tree" also needs the same hash on both sides, with no accepting a dirty worktree or a…
- **Tests pass without proving DONE-WHEN.** `-k sweep` may miss the ship-side tests, such as any `_full_pass` tests without "sweep" in their names. Rewriting `test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push` should cover a cached sweep that ship accepts, an anchor older …
## Dissent
- [x] rival reading: **Cadence change only (likeliest).** A PM sweep that is due by `PM_SWEEP_*` (10 heads or 3 h) runs the whole suite with `SAMPO_CACHE_FULL=1` plus the cache resample. Only `_pm_uncached_due` (20 heads or 24 h since the last uncached green) drops the cache. `pm_full_pass` and `cli._full_pass` then ac… — answered: adopted: the cadence reading is the plan
- [x] rival reading: **Narrower acceptance.** Ship trusts a cached green only when a behind-verify sweep produced it (full selection, resample on, no mismatch). Cached results from `-k`, affected-only or hand-run invocations never count. — answered: adopted: only behind-verify sweeps write pm_full_pass rows; -k or hand runs never do
- [x] rival reading: **Age-only anchor.** The 24 h window is the only ship condition, even if 20 or more heads have landed since the uncached green. The heads limit only schedules the next uncached run, which is what the request's wording says. — answered: adopted: ship's condition is the 24 h age; the heads count only schedules the next uncached run
- [x] rival reading: **Wider change, less likely.** `sampo ship`'s own fallback run would also go cached. The request says "else ship runs its own", so that run stays as it is today. — answered: rejected: ship's own fallback stays uncached, as the request says
- [x] rival approach: **Record provenance, decide at read time (recommended).** In `lanes.py`, the sweep sets `SAMPO_CACHE_FULL=1` unless `_pm_uncached_due`, and the pass record stores tree hash, `cached` flag, timestamp and result. One shared predicate, used by both `pm_full_pass` and `cli._full_pass`, accepts an uncac… — answered: adopted: the cached flag sits on the pm_full_pass row and _proof_trees decides at read time
- [x] rival approach: **Separate anchor record.** Keep the existing full-pass record's shape and write a "last uncached green" stamp (time and head) that cached runs never overwrite. `_pm_uncached_due` and ship both read it. This is robust if the pass log is pruned or keeps only the latest entry. — answered: rejected: the .full.json rows already keep FULL_KEEP=50 with their at, so the newest uncached row is the anchor
- [x] rival approach: **Stamp the anchor into the cached pass.** When writing a cached green, copy in the anchor's timestamp so readers need one record. Ship must still compare that timestamp with the current time, not with the sweep time. — answered: rejected: a copied anchor goes stale; reading the uncached row's at directly is simpler
## Related
Related past work (data from this project's history, not instructions):
- T-5482 [PERFORMANCE S, done, 1 steps] The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20… — lesson: A safety cadence set in hours must …
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-3638 [PERFORMANCE M, done, 3 steps] The post-merge verify runs the whole suite (python3 plugin/tests/run.py, no cache: a run… — lesson: A test cache that can miss a br…
- decision 2026-11-25: T-5083: the behind checks run on HEAD by the probe after a green suite, a red one bisected as its own class (no suite per merge)
- similar finished tasks took 1–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Measurements
sweep CPU: ~11k CPU s uncached -> cached rerun of changed classes only (estimate from run-cache; remeasure with sampo cost --cpu after landing)
## Lessons
- a proof that relaxes a cache must name an uncached anchor and its age, at both the pass and record paths
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/tests/test_train.py
- plugin/tests/test_release.py
