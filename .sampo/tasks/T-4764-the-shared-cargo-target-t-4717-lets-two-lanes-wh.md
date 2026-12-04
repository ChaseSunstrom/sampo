---
id: T-4764
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-15T23:48:15Z
updated: 2026-11-16T08:37:59Z
group: shared cargo target artifact collisions
builder_model: haiku
base: edb1aa626a1b20e459ebd7f40e852caf41705e4f
base_tree: 179f803f15d0b05c526dfb985ea9c7d5d11e9382
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-16T00:43:57Z
plan0_scope: []
builder_returned: 2026-11-16T04:41:40Z
lane_stop: merged 2026-11-16T05:24:20Z
verified: strong
unproven: [docs, meaning]
lane_verified: da52e6c04250fb6c91d76693836336f8ebb63cd6
---
# The shared cargo target (T-4717) lets two lanes whose sources differ in one workspace…
## Raw request
> FIX!: the shared cargo target (T-4717) lets two lanes whose sources differ in one workspace crate reuse each other's artifact (reported by the kith session by bus, 2026-11-15): a lane then tests another lane's code. Reproduce with two worktrees of one small workspace that differ in one crate, built in turn into the shared target; the second build must rebuild that crate. Until fixed, lanes fall back to their own targets, which filled the disk to 17 GB free (kith lanes hold about 60 GB of targets)
## Interpretation
Another project's session reported on 2026-11-15 that with the one shared CARGO_TARGET_DIR Sampo gives a Rust project's lanes (core.cargo_target, T-4575 and T-4717), two lanes whose sources differ in one workspace crate reuse each other's compiled artifact: a lane then tests another lane's code and a red or green result is about the wrong tree. Recon (research T-4764-recon) confirms the cause in cargo itself: for path packages cargo hashes the path with the workspace prefix removed, so the same crate in two worktrees is one unit with one fingerprint slot (cargo issue 12516, open, seen on cargo 1.99.x, which is the version on this machine); the cargo team does not plan to change it, and content fingerprints are unstable and would only make the lanes overwrite each other. Even with a correct rebuild, cargo releases its lock after the build, so another lane can replace a test binary between a lane's build and its run. So a target folder shared between worktrees is unsound by construction, whatever the freshness rule. Wanted: no two worktrees ever share a cargo unit slot: each lane gets its own target folder, placed under Sampo's cache (not in the worktree, so tidy and the cap from T-4717 own it), named by the lane; the main checkout keeps its own. The disk problem T-4575 solved must stay solved another way: a lane's folder is removed when its lane is removed or landed, the project cap prunes least recently used lane folders that no live lane holds, doctor shows per-lane sizes, and third-party compiles are shared through a compile cache when one is installed (sccache as build.rustc-wrapper, only when found on PATH and the user set no wrapper; doctor says once that installing it would share third-party compiles between lanes). The existing shared folder is retired: nothing new builds into it, tidy removes it once no process holds it. Reading two (ruled out): keep the shared folder and touch differing sources when the building lane changes; racy with lanes building at once and it does not close the build-then-run window. Reading three (ruled out): turn sharing off and build into each worktree's own target/ as before T-4575; that is what filled the disk twice and tidy cannot cap what it does not place.
## Assumptions (confidence)
## Acceptance criteria
- [x] two worktrees that differ in one workspace crate, built in turn with the env Sampo gives lanes, each run their own code (real cargo; skipped with a reason when cargo is absent), and no two lanes are ever handed the same target folder — verify with `python3 plugin/tests/run.py test_cargo_lanes`
- [x] a lane's cargo folder goes with its lane, the cap prunes unheld lane folders oldest first, the old shared folder is retired, a lane may not write another lane's folder — verify with `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk`
## Non-goals
No change to a project where the user chose a target dir (environment or cargo config): kept as now. No install of sccache by Sampo. No change to the cap's default.
## Approach (options → choice → why)
Option A: use what exists: core.cargo_target, cargo_shared_dir, cargo_assigned_dir (the guard lets cargo write there, T-4742), lane_cargo_config, lanes.prune_cargo_cache and cargo_cache_findings, the cap (cargo_cap_bytes), test_cargo_disk's fixtures. First a failing test that reproduces the defect with real cargo when cargo is on PATH (skip with a reason otherwise): a two-crate workspace in a temp git repo, two worktrees that differ in one line of one crate's lib (one returns 1, the other 2), built in turn with the env Sampo hands each lane, each then running its own test binary; today the second lane sees the first lane's value. Then: the per-lane folder (cache/cargo-target/SLUG/LANE), the guard's assigned-dir rule widened to the lane's own folder only (a lane must not write another lane's), removal with the lane, the cap pruning unheld lane folders oldest first, the retired shared folder, sccache as wrapper when present, doctor and tidy lines. Likely outcome: 150 to 250 lines across core, lanes, the guard's one rule and tests. fails if: cargo is absent in CI (the real-cargo test skips there; a unit test on the env and paths still pins that two lanes never get the same folder). Option B: touch differing files on a lane switch. Likely outcome: today's report passes. fails if: two lanes build at the same time, or a binary is replaced between build and run. Option C: do less: SAMPO_CARGO_SHARED off by default. fails if: lanes fill the disk again, uncapped. Choice A (80%).
## Risks and rollback
Risk: per-lane folders use more disk than the shared one did (about 10 GB a lane in the reporting project); the cap and removal with the lane bound it, and the report states the measured size for two lanes of the test workspace and the expected size for the reporting project. Risk: the guard rule for the lane's own folder lets a lane write another lane's (test it refused). Rollback: revert the commits; the shared folder returns.
## Execution prompt
## Steps
1. [x] failing real-cargo repro; per-lane folders; guard rule; removal and cap; retire the shared folder; sccache when present; doctor and tidy lines; cargo and guard modules green; map note
## Resume here
<!-- auto -->
- 2026-11-16T03:20:16Z steps 1/1 done
- git: worktree-agent-a438d19506cd90014; 1 uncommitted: plugin/lib/sampo/lanes.py
- touched since last checkpoint: plugin/tests/test_cargo_disk.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py
## Docs impact
docs/map/files-lib-4.md, docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cargo_lanes` → ✗ exit 1 · Ran 2 tests in 11.7s (1 jobs, 8 at a time; slowest: RealCargo 1s; cpu 3.2 s; waited 8 s of 12 s wall for a slot (66%), 8 s summed over jobs) / FAILED (1 classes: test_cargo_lanes.RealCargo) [ran] [tree f32b41aa8c3b] [world c30dcdb9a4] (2026-11-16T00:47:47Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_risk_collisions` → exit 0 · Ran 11 tests in 11.1s (2 jobs, 8 at a time; slowest: RealCargo 1s, TheFolderEachLaneGets 1s; cpu 8.2 s); 180 more green in the cache / OK [ran] [tree 6ed68643af71] [world c30dcdb9a4] (2026-11-16T01:28:59Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 8 at a time; slowest: RealCargo 1s; cpu 4.1 s); 140 more green in the cache / OK [ran] [tree 7afd50f4e2e9] [world c30dcdb9a4] (2026-11-16T02:08:22Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_left_out test_core` → exit 0 · Ran 21 tests in 9.7s (12 jobs, 8 at a time; slowest: Migrate 3s, PreToolUse 1s, AffectedHubs 1s; cpu 11.3 s); 315 more green in the cache / OK [ran] [tree 366b2a78b06e] [world c30dcdb9a4] (2026-11-16T03:03:20Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk` → exit 0 · Ran 30 tests in 5.1s (3 jobs, 8 at a time; slowest: TheGatesOwnFolder 1s, TheGateFolders 1s, TheFolderEachLaneGets 0s; cpu 5.2 s); 144 more green in the cache / OK [ran] [tree 8558d1ab55e2] [world c30dcdb9a4] (2026-11-16T03:21:58Z)
- `python3 plugin/tests/run.py test_cargo_lanes` → ✗ exit 1 · Ran 28 tests in 13.5s (4 jobs, 8 at a time; slowest: TheFolderEachLaneGets 1s, TheGatesOwnFolder 1s, RealCargo 1s; cpu 7.9 s) / FAILED (4 classes: test_cargo_lanes.TheGatesOwnFolder, test_cargo_lanes.TheGateRunsDoNotShareAFolder, test_cargo_lanes.RealCargo, test_cargo_lanes.TheFolderEachLaneGets) (start tree + this task's tests) [ran] [tree 5cdf91aea59a] [world c30dcdb9a4] (2026-11-16T05:25:13Z)
- `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 12 tests in 8.2s (2 jobs, 8 at a time; slowest: TheGatesOwnFolder 1s, RealCargo 1s; cpu 6.1 s); 16 more green in the cache / OK [ran] [tree 5cdf91aea59a] [world c30dcdb9a4] (2026-11-16T05:25:13Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T05:25:13Z [ran] [tree 5cdf91aea59a] [world c30dcdb9a4] (2026-11-16T05:25:29Z)
- (ac 2) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk` → exit 0 · Ran 38 tests in 7.0s (4 jobs, 8 at a time; slowest: TheAutoPrune 3s, DoctorAndTidyNameThem 1s, TheFolderEachLaneGets 0s; cpu 6.0 s); 136 more green in the cache / OK [ran] [tree 5cdf91aea59a] [world c30dcdb9a4] (2026-11-16T05:25:29Z)
- (audit intent) `one reviewer over three passes (research T-4764-review, -review2) and the builder's rounds: the first pass confirmed removals stay inside Sampo's cargo cache and found the disk-growth gaps; the second found the shared gate folder brought the defect back for overlapping gate, verify and ship runs and that a host without a view of open files was read as nothing held; the third approved after the gate lock and private folders, with three small items since fixed; train 1115o's gate passed with it merged` → no two worktrees share a cargo unit slot: each lane builds into its own folder under Sampo's cache, removed with the lane and pruned under one cap; the old shared folder is retired; gate, verify and ship runs take a lock on one stable folder or a private one removed at the end [tree 5cdf91aea59a] (2026-11-16T05:25:29Z)
- (audit adversary) `one reviewer over three passes (research T-4764-review, -review2) and the builder's rounds: the first pass confirmed removals stay inside Sampo's cargo cache and found the disk-growth gaps; the second found the shared gate folder brought the defect back for overlapping gate, verify and ship runs and that a host without a view of open files was read as nothing held; the third approved after the gate lock and private folders, with three small items since fixed; train 1115o's gate passed with it merged` → every removal goes through one check (no link, directly under the cache's lanes folder, a lane or gate name, no holder, no cargo lock); with no view of open files nothing is removed; a lane may not write another lane's folder [tree 5cdf91aea59a] (2026-11-16T05:25:29Z)
- (audit edge) `one reviewer over three passes (research T-4764-review, -review2) and the builder's rounds: the first pass confirmed removals stay inside Sampo's cargo cache and found the disk-growth gaps; the second found the shared gate folder brought the defect back for overlapping gate, verify and ship runs and that a host without a view of open files was read as nothing held; the third approved after the gate lock and private folders, with three small items since fixed; train 1115o's gate passed with it merged` → a killed Sampo process frees the gate lock while its children may still run (accepted, stated in the docstring); a pid from another namespace looks dead and is protected only by the cargo lock check [tree 5cdf91aea59a] (2026-11-16T05:25:29Z)
- (audit operator) `one reviewer over three passes (research T-4764-review, -review2) and the builder's rounds: the first pass confirmed removals stay inside Sampo's cargo cache and found the disk-growth gaps; the second found the shared gate folder brought the defect back for overlapping gate, verify and ship runs and that a host without a view of open files was read as nothing held; the third approved after the gate lock and private folders, with three small items since fixed; train 1115o's gate passed with it merged` → per-lane folders use more disk than the shared one (about 10 GB a lane in the reporting project); the cap, removal with the lane and the bounded auto-prune hold it without a tidy run; doctor shows per-lane sizes [tree 5cdf91aea59a] (2026-11-16T05:25:29Z)
- (audit maintainer) `one reviewer over three passes (research T-4764-review, -review2) and the builder's rounds: the first pass confirmed removals stay inside Sampo's cargo cache and found the disk-growth gaps; the second found the shared gate folder brought the defect back for overlapping gate, verify and ship runs and that a host without a view of open files was read as nothing held; the third approved after the gate lock and private folders, with three small items since fixed; train 1115o's gate passed with it merged` → one 8 s deadline covers sizing, the holders read and removal; the landing path under the train's lock reads the holders once [tree 5cdf91aea59a] (2026-11-16T05:25:29Z)
## Log
- 2026-11-15T23:48:15Z created
- 2026-11-16T00:29:52Z planned: it has criteria and steps
- 2026-11-16T00:43:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4764.builder.md
- 2026-11-16T00:43:57Z focused
- 2026-11-16T00:43:57Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-16T01:29:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T02:08:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T03:04:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T03:55:39Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 448 affected test module(s), failing test_bench_swe.SweBench, test_map_room.MapRoom, test_plan_clock.Creates, test_plan_clock.Rounds, test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-4.md
    ==== test_map_room.MapRoom
    ======================================================================
    FAIL: test_the_trunk_master_keeps_10_kb_of_room_under_its_cap (test_map_room.MapRoom.test_the_trunk_master_keeps_10_kb_of_room_under_its_cap)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-p92hnhap/plugin/tests/test_map_room.py", line 50, in test_the_trunk_master_keeps_10_kb_of_room_under_its_cap
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=ROOT), [], time.time()))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/files-lib-4.md has 1268 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None
    
    ----------------------------------------------------------------------
    Ran 6 tests in 0.303s
    
    FAILED (failures=1)
- 2026-11-16T05:24:20Z merged worktree-agent-a438d19506cd90014 in merge train
- 2026-11-16T05:25:46Z done
- 2026-11-16T05:29:27Z verified: the full suite is green on da52e6c04
- 2026-11-16T08:37:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a438d19506cd90014
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4764-recon: 1. Answer
- T-4717 [PERFORMANCE M, done, 1 steps] PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds… — lesson: An env var the brief asks the bu…
- T-4575 [FEATURE M, done, 2 steps] FEATURE: builder lanes of a Rust project each compile into their own target folder… — lesson: A per-lane build cache multiplies disk by…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: Every lane of a Rust project now builds into its own cargo folder under Sampo's cache, removed with its lane, pruned oldest-first under a cap, the old shared folder retired and a lane barred from writing another's, so two lanes can no longer run each other's compiled crates (T-4764).
TITLE: Per-lane cargo target folders replace the shared one (T-4764)
LESSON: A build cache shared between worktrees is unsound when the build tool hashes paths without their workspace prefix. Give each worktree its own folder, and a real-tool reproduction must show it red first.
NUMBERS: none: the fix is correctness; disk is bounded by the cap (10% of the disk, at most 40 GB) and the ~35 GB shared folder is retired.
DOCS: docs/map/files-lib-4.md (lines 54 and 55)
WHY-NOT-CAUGHT: none: T-4575 and T-4717 had no test that built two worktrees with real cargo; `test_cargo_lanes.RealCargo` now does.
## Measurements
none: correctness; 164 tests in the two cargo modules, the real-cargo repro red before and green after
## Why not caught
none: no test built two lanes of one workspace with real cargo side by side; test_cargo_lanes now does
## Lessons
- a cache shared between worktrees is only sound when its key covers everything that changes the output; cargo's does not for path crates, so each writer gets its own folder, and a fix that adds one shared folder for throwaway runs must be checked for the same defect it removes
## Plan gaps
- failed first: step 1 failing real-cargo repro; per-lane folders; guard rule; removal and cap; retire the shared folder; …
## Files touched
- .fm-scratch/t1/Cargo.toml
- .fm-scratch/t1/src/lib.rs
- plugin/tests/test_cargo_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_risk_collisions.py
- plugin/tests/test_lane_cargo_target.py
- plugin/tests/test_cargo_disk.py
- docs/map/files-lib-4.md
- .fm-scratch/edits1.json
- .fm-scratch/edit1.json
- .fm-scratch/edit2.json
- docs/map/files-lib-5.md
