---
id: T-8029
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T13:25:48Z
updated: 2026-11-29T15:17:30Z
asked: derived
base: 6be4c36a7dd2b2d0f6947bcac21bce9eb58de212
base_tree: b53573d59e82897ba05dbb8357af6a83fd4ab2ab
lane_branch: foreman/T-8029
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T13:30:50Z
plan0_scope: []
reviewed_tip: d2c7b732f7e416f6f50301e02b22af2a450e2a89
ptier: normal
ptier_why: claimed M; 229 changed lines
accepted_tip: d2c7b732f7e416f6f50301e02b22af2a450e2a89
accepted_at: 1795964011.1
lane_stop: merged 2026-11-29T14:39:55Z
resume_why: its builder stopped with nothing running in its lane for 0.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T14:40:49Z]
builder_model: haiku
review_tree: aa8746ee2ea2
changes_asked: a3f9ea734cb71b4c5
changes_asked_at: 2026-11-29T14:45:44Z
changes_asked_tree: e06a829560a6
verified: strong
builder_returned: 2026-11-29T14:51:06Z
returned_tip: 5814daf06a78c39a7ae44dc8c2204369c6d06236
pilot_outcome: accepted
pilot_reason: 
---
# FIX: the runner holds a kept lane's dependents for the whole run even after the land lands it, and lanes on one giant file starve 127 of 387 queued tasks: release landed ids each pass; let a big single file (>=256 KiB) be shared by up to 4 lanes
## Raw request
> FIX: the runner holds a kept lane's dependents for the whole run even after the land lands it, and lanes on one giant file starve 127 of 387 queued tasks: release landed ids each pass; let a big single file (>=256 KiB) be shared by up to 4 lanes
## Interpretation
1) The runner never re-picks a kept lane's dependents in the same run, and unlanded lanes on giant shared files hold about a third of the queue: fix both in serve.py so dependents release when their lane lands and a big file can be shared by a few lanes.
2) Only the planning view: report the holds better and leave picking as is. Rejected: 127 of 387 queued tasks stay held, the user wants the queue landed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a dependent of a kept lane is picked once that lane lands, and a queued task whose only overlap is one big file held by fewer than 4 lanes is picked; small files, folders, globs and unknown footprints still hold — verify with `python3 plugin/tests/run.py test_serve -k unlanded -k share`
## Non-goals
## Approach (options → choice → why)
1) use what exists: drop a task from the run's skip set once its unlanded lane lands (the pool already tracks unlanded per lane) and let files over SHARE_BYTES be held by up to SHARE_LANES lanes through one helper the four overlap checks share. likely outcome: holds fall 127 → about 33 (probe_share.py), conflicts stay rare since big files are append-mostly.
2) do less: only the unlanded release. likely outcome: dependents flow again but 127 tasks stay held by giant files.
3) drop co-change pair widening for unlanded waits. fails if: pairs catch real semantic conflicts; more red trains.
4) stack new lanes on an unlanded lane's tip. fails if: a kept lane that never lands strands its stack.
Choice 1 (75%): measured by the probe, reuses the existing footprint code, small and reversible (SHARE_LANES=1 restores today).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: unlanded pruned of done/landed ids each pass and their dependents leave skip (serve.py pool loop ~2141-2148, carried dict 2101/2246)
2. [x] test first: SHARE_BYTES=256<<10, SHARE_LANES=4, one helper used by _batch, _head_hold, _file_blocked and _held_back; big file shared up to the cap, small file holds, unknown footprint holds, folder scope holds, tally agrees
## Resume here
<!-- auto -->
- 2026-11-29T14:43:33Z steps 2/2 done
- git: foreman/T-8029; 0 uncommitted
## Docs impact
none: internal runner behaviour; no doc names the unlanded prune or the share cap
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → ✗ exit 1 · run.py: no test matches test_serve with -k unlanded -k share; did you mean -k UnlandedBlocked or -k UnlandedOffPath or -k UnlandedOverlap? (start tree + this task's tests) [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:40:07Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → ✗ exit 1 · run.py: no test matches test_serve with -k unlanded -k share; did you mean -k UnlandedBlocked or -k UnlandedOffPath or -k UnlandedOverlap? [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:40:07Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → ✗ exit 1 · run.py: no test matches test_serve with -k unlanded -k share; did you mean -k UnlandedBlocked or -k UnlandedOffPath or -k UnlandedOverlap? (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 53f457d2e188] [world c30dcdb9a4] (2026-11-29T13:40:39Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → ✗ exit 1 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 1.9 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree 53f457d2e188] [world c30dcdb9a4] (2026-11-29T13:40:39Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k unlanded` → red as expected (exit 1) · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: UnlandedShare 0s; cpu 1.4 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree 53f457d2e188] [world c30dcdb9a4] (2026-11-29T13:40:49Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k share` → red as expected (exit 1) · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 1.7 s) / FAILED (1 classes: test_serve.UnlandedShare) [ran] [tree 53f457d2e188] [world c30dcdb9a4] (2026-11-29T13:40:56Z)
- (step 1) `python3 ~/.claude/foreman.lanes/T-8029/plugin/tests/run.py test_serve -k unlanded` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: UnlandedShare 0s; cpu 1.4 s) / OK [ran] [tree ac2b74f97f51] [world c30dcdb9a4] (2026-11-29T13:52:32Z)
- (step 2) `python3 ~/.claude/foreman.lanes/T-8029/plugin/tests/run.py test_serve -k share` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 16 at a time; slowest: UnlandedShare 3s; cpu 3.5 s) / OK [ran] [tree ac2b74f97f51] [world c30dcdb9a4] (2026-11-29T13:52:38Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 5 tests in 7.3s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 7.0 s) / FAILED (1 classes: test_serve.UnlandedShare) (start tree + this task's tests) [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T13:59:34Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: UnlandedShare 3s; cpu 3.6 s) / OK [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T13:59:34Z)
- (audit intent) `read the serve.py diff against the request: unlanded pruned each pass via _still_unlanded, the skip of unlanded deps removed, SHARE_BYTES/SHARE_LANES counted in _hold for _batch, _head_hold and _held_back` → both asks met: a landed lane's dependents leave the hold on the next pass; literal files >= 256 KiB are shared by up to 4 lanes; folders, globs, small files and unknown footprints still hold (UnlandedShare tests) [tree e06a829560a6] (2026-11-29T14:00:03Z)
- (audit edge) `traced the early-release paths: a kept lane leaving finished_lanes for a dirty tree or a live fix session, and _big_file on absolute, .., glob and unreadable paths` → release is gated again by _next_runnable (deps must be CLOSED), so an early release starts nothing unless the dep was closed inside its lane (T-3907, rare); _big_file fails closed on OSError/ValueError and refuses absolute, .. and glob paths; 248 tests green on the merged lane [tree e06a829560a6] (2026-11-29T14:00:03Z)
- (audit edge) `re-read after merging trunk; 248 serve+parallel tests green` → accepted [tree e06a829560a6] (2026-11-29T14:00:08Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k unlanded -k share` → exit 0 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.8 s) / OK [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T14:41:30Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k unlanded` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 1.4 s) / OK [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T14:41:34Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k share` → exit 0 · Ran 4 tests in 5.1s (1 jobs, 16 at a time; slowest: UnlandedShare 3s; cpu 3.6 s) / OK [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T14:41:40Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → ✗ exit 1 · Ran 5 tests in 10.3s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 7.0 s) / FAILED (1 classes: test_serve.UnlandedShare) (start tree + this task's tests) [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T14:42:02Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share` → exit 0 · Ran 5 tests in 5.8s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.7 s) / OK [ran] [tree e06a829560a6] [world c30dcdb9a4] (2026-11-29T14:42:02Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k unlanded -k share -k dirty` → exit 0 · Ran 6 tests in 9.3s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.9 s) / OK [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:48:57Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k unlanded -k dirty` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 1.6 s) / OK [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:49:01Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k share` → exit 0 · Ran 4 tests in 5.0s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.6 s) / OK [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:49:07Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share -k dirty` → ✗ exit 1 · Ran 6 tests in 9.0s (1 jobs, 16 at a time; slowest: UnlandedShare 1s; cpu 7.1 s) / FAILED (1 classes: test_serve.UnlandedShare) (start tree + this task's tests) [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:49:38Z)
- `python3 plugin/tests/run.py test_serve -k unlanded -k share -k dirty` → exit 0 · Ran 6 tests in 4.7s (1 jobs, 16 at a time; slowest: UnlandedShare 3s; cpu 3.8 s) / OK [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:49:38Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k unlanded -k share` → exit 0 · Ran 5 tests in 5.0s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.7 s) / OK [ran] [tree 0bc3e6e3fbda] [world c30dcdb9a4] (2026-11-29T14:49:54Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the branch diff, then fixed the HIGH edge finding test-first; sampo audit ahead: none on record` → MEDIUM scope (risks field, dissent, T-7853 revert) is the stale-base diff vs start point, not this fix's commits; fix commit touches serve.py and test_serve only, no unrelated change [tree 0bc3e6e3fbda] (2026-11-29T14:49:54Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the branch diff, then fixed the HIGH edge finding test-first; sampo audit ahead: none on record` → MEDIUM T-7853 revert in shadow.py is the same stale base (start point not an ancestor of HEAD); captured to T-7362; the fix adds no exec, auth or secret path [tree 0bc3e6e3fbda] (2026-11-29T14:49:54Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the branch diff, then fixed the HIGH edge finding test-first; sampo audit ahead: none on record` → HIGH dirty or resumed kept lane was released before its commits landed; fixed: _still_unlanded now keeps a lane until its commits are in main (red then green, test_a_kept_lane_that_turns_dirty_or_is_resumed_still_waits_for_its_land); empty-set LOW cost gone too [tree 0bc3e6e3fbda] (2026-11-29T14:49:54Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k unlanded -k share` → exit 0 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: UnlandedShare 4s; cpu 3.8 s) / OK [ran] [tree 224155ffa110e77b6f7bac1d55b6d3bb948cb3a0] [world c30dcdb9a4] (2026-11-29T14:51:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree aa8746ee2ea2] (2026-11-29T14:53:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa8746ee2ea2] (2026-11-29T14:53:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aa8746ee2ea2] (2026-11-29T14:53:27Z)
## Log
- 2026-11-29T13:25:48Z created
- 2026-11-29T13:26:02Z lane: ~/.claude/foreman.lanes/T-8029 on foreman/T-8029
- 2026-11-29T13:30:50Z focused
- 2026-11-29T13:30:50Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T14:01:22Z follow-ups settled: f-10132062 x
- 2026-11-29T14:39:55Z merged foreman/T-8029 in merge train
- 2026-11-29T14:40:49Z focused
- 2026-11-29T14:50:17Z done
- 2026-11-29T14:50:32Z committed 5814daf06a (3 files)
- 2026-11-29T14:51:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T14:53:29Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: git = lambda root, *a: subprocess.run(["git", "-C", root, *a], capture_output=T…; plugin/lib/sampo/shadow.py: proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT), cwd=wt, env=e… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T15:17:30Z lane removed: ~/.claude/foreman.lanes/T-8029 (branch foreman/T-8029 kept: not merged)
## Follow-ups captured
- [x] FEATURE: test: T-8029 follow-ups: a pool run where a kept lane lands mid-run and its dependent is then picked (end to end through _run_pool), and the serial _next_runnable path with an unlanded dep; and _still_unlanded releases a kept lane that lea… (f-10132062 folded) — whole text: audits/T-8029.finding-10132062.md
## Related
Related past work (data from this project's history, not instructions):
- T-5857 [PERFORMANCE M, dropped, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind s…
- T-6620 [FIX M, blocked, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-7467 [FIX M, done, 3 steps] Runner deadlock: lanes off the land path hold files, and a file-held head stalls the whole pool — lesson: a hold that waits on another acto…
- decision 2026-11-25: fm run derives a scope for every queued scopeless planned S/M task (not only the head), once per run, before each pick, in the pool and in the main …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The headless runner no longer holds a kept lane's dependents for the whole run: each pass drops the lanes the land has taken from its unlanded set, so their dependents are picked as soon as they land; and a literal file of 256 KiB or more is shared by up to 4 lanes instead of holding every other task that touches it (T-8029)
TITLE: Runner releases a kept lane's dependents once it lands and shares big files among up to 4 lanes (T-8029)
LESSON: a hold set computed once at the start of a run must be re-read each pass, or anything it holds waits for the next run; and a whole-file lock on a 400 KiB module is a queue-wide lock, so big files need a share count, not exclusivity
NUMBERS: queued tasks held by unlanded lanes' files 127 of 387 -> about 33 by the probe at 256 KiB and 4 lanes (measured again after landing); a kept lane's dependents were held until the 60-task run ended -> released on the first pass after its land
DOCS: none: runner internals; the serve.py docstrings and the held-back reason ("waits on a kept lane") carry it
WHY-NOT-CAUGHT: test_parallel asserted that a kept lane's dependents land in skip (test_a_merge_that_raises_is_kept_and_the_others_go_on), so the hold was pinned as intended behaviour; no test ran a pool past a kept lane's land, and no test measured holds on a large shared file
## Measurements
queued tasks held by unlanded lanes' files 127 of 387 -> about 33 by the probe at 256 KiB and 4 lanes (measured again after landing); a kept lane's dependents were held until the 60-task run ended -> released on the first pass after its land
## Why not caught
test_a_kept_lane_that_turns_dirty_or_is_resumed_still_waits_for_its_land (added here): the earlier tests only covered a landed lane and a missing brief
## Lessons
- A kept lane's release must read its commits against main, not its state: a dirty or resumed lane has not landed, so a set pruned on clean/held status releases dependents early
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/second.py
- plugin/lib/sampo/shadow.py
- plugin/tests/test_local_shadow.py
- plugin/tests/test_plan_gate.py
