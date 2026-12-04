---
id: T-5935
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:00:25Z
updated: 2026-11-22T20:00:25Z
asked: derived
builder_model: sonnet
base: 4d4390ca837f06fe2c1e7c19689490d40e07a82a
base_tree: cbc47aa616b4668637be7db9c0c2ce48690c66ac
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:10:05Z
plan0_scope: []
pilot_for: 2026-11-22T19:39:21Z
review_tree: f7b7596bb70b
reviewed_tip: 4bed729429b7b575a7eb201dcff39f43383c2a09
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795376473.2
resolves: [merge_conflict@2026-11-22T19:37:13Z]
builder_returned: 2026-11-22T19:39:21Z
lane_stop: merged 2026-11-22T19:49:38Z
verified: strong
unproven: [perf-typed]
---
# Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shape run takes only the shape classes whose inputs the train changed
## Raw request
> Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shape run takes only the shape classes whose inputs the train changed
## Interpretation
user: 'why do all tests need to run?' Reading 1 (chosen): the front gate before a merge does more than it must: measured, T-5900's live gate merged in 65 s (12:40:37 to 12:41:42), but the 16-lane train of 12:51:39 had not merged 15 min later, spending its time in 16 holds (4 at a time) and a 10-run hook bench of base and head under load 25. Reading 2 (ruled out here because T-5936 owns it): the full suite behind the merge is the waste; it never delays a merge, it only costs CPU.
## Assumptions (confidence)
## Acceptance criteria
- [x] a train whose lanes touch no hook-loaded file runs no hook bench, one touching only docs runs no shape class, the base bench runs once per base sha, and each land_train event carries per-phase seconds — verify with `python3 plugin/tests/run.py test_train -k SlimGate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: selfgate.needs_timing and hook_map (T-3139) already skip the bench when no hook-loaded file changed, and _live_shape(classes=) (T-5853) already runs a subset; feed them the train's changed files and cache the base bench per base sha. fails if: the base cache key misses a changed bench input. 2) Gate inputs by file set: the bench runs only when changed files meet the hook-loaded set, and the shape run takes only classes whose inputs changed. fails if: a hook-loaded file is missing from the set (the behind bench stays the safety net). 3) Move the hook bench behind the land and revert on a slowdown. fails if: a slow hook lands for minutes. 4) Lower bench runs from 10 to 5. fails if: noise makes it flaky. 5) Do less: only record per-phase seconds (holds, smoke, shape, timing, closes) in the land_train event. fails if: the slow phase stays slow. Choice 1 (85%): with 5 first, since the phase times say which cut matters; the base bench then runs once per base, not per train.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: per-phase seconds in the land_train event; a docs-only lane and a lib lane that hooks don't load: no bench, shape classes limited; a second train on the same base reuses the base bench; then wire the changed-file set into _live_timing and _live_shape
## Resume here
<!-- auto -->
- 2026-11-22T19:13:57Z step 1/1: test-first: per-phase seconds in the land_train event; a docs-only lane and a lib lane that hooks don't load: no bench, shape classes limited; a second train on the same base reuses the base bench; then wire the changed-file set into _live_timing and _live_shape
- git: worktree-agent-ad8e56ff52dd9785f; 3 uncommitted: plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py
## Docs impact
none: internal train phases, no verb or module added
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 8 tests in 5.1s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 4.6 s) / OK [ran] [tree 166aec6eed66] [world c30dcdb9a4] (2026-11-22T19:15:06Z)
- (step 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 8 tests in 5.1s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 4.6 s) / OK [ran] [tree 166aec6eed66] [world c30dcdb9a4] (2026-11-22T19:15:06Z)
- (step 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 8 tests in 3.0s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.8 s) / OK [ran] [tree 166aec6eed66] [world c30dcdb9a4] (2026-11-22T19:15:11Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 8 tests in 18.0s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.8 s; waited 15 s of 18 s wall for a slot (85%), 15 s summed over jobs) / OK [ran] [tree 204b8f8267cb] [world c30dcdb9a4] (2026-11-22T19:17:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 8 tests in 2.9s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.8 s) / OK [ran] [tree 204b8f8267cb] [world c30dcdb9a4] (2026-11-22T19:22:51Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 2.2s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.8 s) / OK [ran] [tree f7b7596bb70b] [world c30dcdb9a4] (2026-11-22T19:27:08Z)
- (step 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 2.8s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.7 s) / OK [ran] [tree f7b7596bb70b] [world c30dcdb9a4] (2026-11-22T19:29:44Z)
- (audit intent) `sampo:fm-reviewer ae1ed3d1eb8f6a60a` → approve, 0 findings, round 2 after 1 changes needed [tree f7b7596bb70b] (2026-11-22T19:32:13Z)
- (audit adversary) `sampo:fm-reviewer ae1ed3d1eb8f6a60a` → approve, 0 findings, round 2 after 1 changes needed [tree f7b7596bb70b] (2026-11-22T19:32:13Z)
- (audit edge) `sampo:fm-reviewer ae1ed3d1eb8f6a60a` → approve, 0 findings, round 2 after 1 changes needed [tree f7b7596bb70b] (2026-11-22T19:32:13Z)
- (audit intent) `fm-reviewer round-2 delta to 166631c46, read train.py shape_classes/_live_timing and SlimGate tests` → clean: the 3 round-1 findings closed (rename_scan always, research/models runs test_docs, skipped bench still judges footprint/verbs) [tree f7b7596bb70b] (2026-11-22T19:32:23Z)
- (audit adversary) `fm-reviewer round 2: tried a docs-only train skipping the namespace scan and two lanes crossing the footprint ratchet together` → held: SHAPE_ALWAYS keeps test_rename_scan; gate(timing=False) holds the merged batch with LIVE_TIMING_HOLD [tree f7b7596bb70b] (2026-11-22T19:32:23Z)
- (audit edge) `fm-reviewer round 2: unknown paths, MASTER.md, git diff failure` → held: unknown paths give the full shape set; git failure runs every phase (fails closed) [tree f7b7596bb70b] (2026-11-22T19:32:24Z)
- (audit intent) `merge of trunk 3acf9ffbf into the approved lane (4bed72942): compared diff(trunk, tip) with the lane's own diff` → identical: 4 files, +261 -15, no conflict markers; round-2 approval stands [tree f66245bf6903] (2026-11-22T19:41:10Z)
- (audit edge) `same merge check plus the builder's reruns on the merged tree (SlimGate+live 22, lane_train live 18, selfgate/left_out/docs 141)` → held: the merge adds nothing beyond the reviewed change [tree f66245bf6903] (2026-11-22T19:41:11Z)
- (audit adversary) `merge-only delta: no new code beyond the reviewed round-2 diff (stat identical)` → held: round-2 adversary findings closed, nothing new in the merge [tree f66245bf6903] (2026-11-22T19:41:11Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 1.8s (1 jobs, 16 at a time; slowest: SlimGate 1s; cpu 1.6 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:50:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4bed72942)` → as recorded before the merge, after lane tip 4bed72942 [tree 41d53b355d33] (2026-11-22T19:50:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4bed72942)` → as recorded before the merge, after lane tip 4bed72942 [tree 41d53b355d33] (2026-11-22T19:50:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4bed72942)` → as recorded before the merge, after lane tip 4bed72942 [tree 41d53b355d33] (2026-11-22T19:50:23Z)
## Log
- 2026-11-22T19:00:25Z created
- 2026-11-22T19:00:37Z set priority=urgent
- 2026-11-22T19:09:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5935.builder.md
- 2026-11-22T19:10:05Z focused
- 2026-11-22T19:10:05Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:23:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:29:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:32:13Z review tree moved 204b8f8267cb to f7b7596bb70b: the delta round's prompt names the lane's head
- 2026-11-22T19:37:12Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py, plugin/tests/test_train.py
- 2026-11-22T19:39:21Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T19:39:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:49:38Z merged worktree-agent-ad8e56ff52dd9785f in merge train
- 2026-11-22T19:50:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:50:29Z done
- 2026-11-22T19:50:29Z land: close commit pending
- 2026-11-22T20:00:24Z committed 2b4ecbcdc (1 file)
- 2026-11-22T20:00:25Z land: close committed
- 2026-11-22T20:00:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad8e56ff52dd9785f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5857 [PERFORMANCE M, planned, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind s…
- T-5936 [PERFORMANCE M, planned, 1 steps] The behind verify runs only the test classes the merged changes reach (import graph from the changed files), with a full-suite s…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
## Close fields
CHANGELOG: A live land train runs the hook timing bench only when a lane changes a file the hooks load and the repo-shape run only for the classes a changed file reaches (docs-only trains run none), and each land_train event carries seconds per phase (T-5935).
TITLE: Slim the live front gate: bench and shape run only on what the train changed (T-5935)
LESSON: gate an expensive check by the files the change touches, and treat a file no rule knows as reaching every check.
NUMBERS: none: no live train timed here; the skipped bench and shape run are pinned by SlimGate tests and the phases are in each land_train event
DOCS: none: internal train phases, no verb or module added
LENSES: cost: one git diff per train instead of two tree extracts plus a bench for most trains; error: unknown file list or stale hook map runs everything, fails closed; races: closes seconds are the closer thread's growth over the train span, approximate; test: `test_slim_a_train_that_touches_no_hook_loaded_file_runs_no_bench` fails without the change; input: changed paths come from git diff -z, matched by prefix only.
## Measurements
none: no live train timed here; the skipped bench and shape run are pinned by SlimGate tests and the phases are in each land_train event
## Lessons
- gate an expensive check by the files the change touches, and treat a file no rule knows as reaching every check.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
