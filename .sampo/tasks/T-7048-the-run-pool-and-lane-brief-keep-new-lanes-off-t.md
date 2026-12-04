---
id: T-7048
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-11-27T01:16:15Z
updated: 2026-11-27T01:54:42Z
asked: derived
builder_model: haiku
base: 67ae76ffc99e0f13d70bb28fc890ad6850625990
base_tree: cc56987a8f4016b1ade5265ac9a30a743f8a8796
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-27T01:21:44Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: c1713ae3af87
changes_asked: a3242ba4699b4ba5a
changes_asked_at: 2026-11-27T01:36:15Z
changes_asked_tree: 0615b8d30980
ptier: normal
ptier_why: claimed M; 143 changed lines
verified: strong
builder_returned: 2026-11-27T01:43:38Z
reviewed_tip: ee96a3076129d3c777a1faddfe66b03e583c8a3c
accepted_tip: ee96a3076129d3c777a1faddfe66b03e583c8a3c
accepted_at: 1795744058.0
pilot_outcome: accepted
lane_stop: merged 2026-11-27T01:54:40Z
---
# The run pool and lane brief keep new lanes off the files of every lane still waiting to land
## Raw request
> The run pool and lane brief keep new lanes off the files of every lane still waiting to land
## Interpretation
Reading 1: the run pool and lane brief skip a planned task whose scope overlaps the changed files of any returned lane still waiting to land, until that lane lands, so new work stops conflicting with the unlanded backlog. Reading 2: the overlap only warns. Ruled out: the criteria require the pool to skip the task.
## Assumptions (confidence)
## Acceptance criteria
- [x] a planned task whose scope overlaps a returned, unlanded lane's changed files is not picked by the pool while that lane waits; a disjoint one is — verify with `python3 plugin/tests/run.py test_serve -k UnlandedOverlap`
- [x] the footprint read costs one git call per lane tip and is cached across picks — verify with `python3 plugin/tests/run.py test_serve -k FootprintCache`
## Non-goals
## Approach (options → choice → why)
1) _batch takes the unlanded lanes' footprints (branch diff names per tip, else the brief scope) as extra running entries, cached per tip. Fails if: the diff read is slow (one git diff --name-only per tip, cached). 2) Symbol leases. Fails if: leases cover only symbols a builder declared. 3) Lower the pool width. Fails if: the user asked for 16 or more. 4) Do less: only the tally line naming the waiting files. Fails if: conflicts keep coming. Choice 1 (80%): reuses the lane list and _overlap already in serve. 5) Use what exists: serve._footprint and serve._overlap already keep a run's own lanes disjoint, and the lane list already knows every returned lane; the fix only adds the unlanded lanes to the running list _batch already takes. Fails if: the lane list lacks returned lanes of earlier runs (then read lanes.pm_records).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_slots.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests first: test_serve -k UnlandedOverlap, FootprintCache
2. [x] serve: _unlanded_footprints(p) from lane list (branch diff names per tip, cached), fed to _batch as running
3. [x] the free-slot tally names 'waits on an unlanded lane's files'
## Resume here
<!-- auto -->
- 2026-11-27T01:35:35Z step 2/3: serve: _unlanded_footprints(p) from lane list (branch diff names per tip, cached), fed to _batch as running
- git: foreman/T-7048; 3 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, plugin/tests/test_serve.py
## Docs impact
none: internal pool behaviour, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap -k FootprintCache` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: UnlandedOverlap 1s, FootprintCache 0s; cpu 2.0 s) / OK [ran] [tree 0615b8d30980] [world c30dcdb9a4] (2026-11-27T01:32:44Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_parallel test_run_slots test_relate test_cli test_board test_live` → exit 0 · Ran 95 tests in 102.0s (92 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 77s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 29s; cpu 538.0 s; waited 68 s of 102 s wall for a slot (67%), 457 s summed over jobs); 552 more green in the cache / OK [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:11Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap -k FootprintCache` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: UnlandedOverlap 1s, FootprintCache 0s; cpu 1.9 s) / OK [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:16Z)
- (audit intent) `fm-reviewer pass` → MEDIUM merging lanes dropped by the running exclusion: fixed, regression test added; LOW test_parallel stub kept (needed so the merged lane is removed, as _integrate_lane does) [tree b0386d9a2aa2] (2026-11-27T01:42:23Z)
- (audit adversary) `fm-reviewer pass` → destructive sinks (killsafe.killpg, c.kill_group) guarded; no new input path [tree b0386d9a2aa2] (2026-11-27T01:42:24Z)
- (audit edge) `fm-reviewer pass` → not fixed, out of this change: merge commits hidden by git log --name-only; an empty glob literal overlaps everything (same as _overlap today); no log when a tip read falls back to brief scope [tree b0386d9a2aa2] (2026-11-27T01:42:24Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedOverlap -k FootprintCache` → ✗ exit 1 · Ran 2 tests in 5.6s (2 jobs, 16 at a time; slowest: UnlandedOverlap 0s, FootprintCache 0s; cpu 5.1 s) / FAILED (2 classes: test_serve.UnlandedOverlap, test_serve.FootprintCache) (start tree + this task's tests) [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:42Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedOverlap -k FootprintCache` → exit 0 · Ran 2 tests in 1.4s (2 jobs, 16 at a time; slowest: UnlandedOverlap 0s, FootprintCache 0s; cpu 1.5 s) / OK [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:42Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: UnlandedOverlap 0s; cpu 1.3 s) / OK [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:53Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k FootprintCache` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: FootprintCache 0s; cpu 1.2 s) / OK [ran] [tree b0386d9a2aa2] [world c30dcdb9a4] (2026-11-27T01:42:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6561779518b7] (2026-11-27T01:45:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c1713ae3af87] (2026-11-27T01:47:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c1713ae3af87] (2026-11-27T01:47:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c1713ae3af87] (2026-11-27T01:47:36Z)
## Log
- 2026-11-27T01:16:15Z created
- 2026-11-27T01:16:24Z set priority=urgent
- 2026-11-27T01:17:08Z lane: ~/.claude/foreman.lanes/T-7048 on foreman/T-7048
- 2026-11-27T01:18:08Z lane removed: ~/.claude/foreman.lanes/T-7048
- 2026-11-27T01:18:11Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T01:19:39Z unblocked
- 2026-11-27T01:21:30Z lane: ~/.claude/foreman.lanes/T-7048 on foreman/T-7048
- 2026-11-27T01:21:44Z focused
- 2026-11-27T01:21:44Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-27T01:21:54Z focused
- 2026-11-27T01:29:42Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_parallel.py']
- 2026-11-27T01:29:42Z scope widened to plugin/tests/test_parallel.py: its merge stub must remove the lane it lands, as _integrate_lane does (fm lane rm); without it a merged lane stays unlanded and blocks the overlapping task (the new wait). Named in the brief's blast radius.
- 2026-11-27T01:32:48Z focused
- 2026-11-27T01:36:55Z step 2-3: _unlanded fed to _batch and _held_back (running exclusion dropped per audit: merging lanes hold their files); tally line 'waits on an unlanded lane's files'
- 2026-11-27T01:43:13Z affected tests waived: the full gate runs at the lane's merge; this close ran the 7 modules the change touches (577 tests OK) plus red→green
- 2026-11-27T01:43:17Z done
- 2026-11-27T01:43:24Z committed 565e5d6e7 (4 files)
- 2026-11-27T01:43:38Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T01:54:40Z merged foreman/T-7048 in merge train
- 2026-11-27T01:54:42Z lane removed: ~/.claude/foreman.lanes/T-7048
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- T-5725 [FIX M, done, 2 steps] Dependent lanes are built on a base that lacks their dependency (T-5710 read a key… — lesson: A brief's base must be derived from the task'…
- T-6808 [FEATURE M, planned, 5 steps] Batch: A merge train whose same failing class …; Left out of T-5591: OVERLAP with T-5593…; A train resolves pure-insert…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Why not caught
none: the pool's pick had no test that a waiting lane's real files count; UnlandedOverlap now covers it
## Lessons
- A waiting lane's real files, not its brief's scope, decide what a queued task waits for; a merging lane still waits
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_parallel.py
