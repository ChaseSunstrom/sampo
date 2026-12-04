---
id: T-5874
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:50:58Z
updated: 2026-11-22T20:31:03Z
asked: derived
builder_model: sonnet
base: 002c17ee6a259722d9276825117c17a3a79232d7
base_tree: d120bc06eb7caa60101e6a02475d453e7d8445fe
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T15:51:28Z
plan0_scope: []
pilot_for: 2026-11-22T16:01:31Z
review_tree: 1ee4cdcd609c
builder_returned: 2026-11-22T16:01:31Z
reviewed_tip: 0c8a908453e3c6a07f837dfc2779d435f5aabbbb
ptier: small
ptier_why: claimed S
accepted_at: 1795363414.7
lane_stop: merged 2026-11-22T16:13:52Z
verified: strong
unproven: [docs, perf-typed]
---
# Lane cargo cap ignores free disk: 65 GB of kith lane folders under a 91 GB cap while the disk has 5 GB free
## Raw request
> Lane cargo cap ignores free disk: 65 GB of kith lane folders under a 91 GB cap while the disk has 5 GB free
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] prune_cargo_cache's effective cap shrinks by the shortfall when free space on the state disk is under CARGO_FREE_FLOOR (default 15 GB, SAMPO_CARGO_FREE_FLOOR_BYTES overrides), still never removing a folder used in the last hour or held — verify with `python3 plugin/tests/run.py test_lanes -k FreeFloor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: cap 100 GB, folders 60 GB, free 5 GB, floor 15 GB: prune removes the least recently used folders until 10 GB is freed (or nothing removable is left); free 20 GB: removes nothing
2. [x] core.cargo_cap_bytes gains free-floor input (shutil.disk_usage on state_dir); prune_cargo_cache uses min(cap, size - shortfall)
3. [x] auto_prune's line names the reason: 'free disk under its floor'
## Resume here
## Docs impact
docs/map/files-lib-8.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor 2>&1 | tail -30` → ✗ exit 1 · Ran 9 tests in 4.5s (1 jobs, 16 at a time; slowest: FreeFloor 1s; cpu 4.1 s) / FAILED (1 classes: test_lanes.FreeFloor) [ran] [tree 8c0e2a0a6724] [world c30dcdb9a4] (2026-11-22T15:52:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor 2>&1 | tail -30` → exit 0 · Ran 9 tests in 1.6s (1 jobs, 16 at a time; slowest: FreeFloor 0s; cpu 1.4 s) / OK [ran] [tree ddb780776fe5] [world c30dcdb9a4] (2026-11-22T15:53:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor 2>&1 | tail -30` → exit 0 · Ran 9 tests in 1.6s (1 jobs, 16 at a time; slowest: FreeFloor 0s; cpu 1.4 s) / OK [ran] [tree ddb780776fe5] [world c30dcdb9a4] (2026-11-22T15:53:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor` → exit 0 · Ran 9 tests in 1.7s (1 jobs, 16 at a time; slowest: FreeFloor 0s; cpu 1.4 s) / OK [ran] [tree ddb780776fe5] [world c30dcdb9a4] (2026-11-22T15:53:16Z)
- (step 2) `python3 plugin/tests/run.py test_cargo_disk test_cargo_lanes` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 195 more green in the cache / OK [ran] [tree ddb780776fe5] [world c30dcdb9a4] (2026-11-22T15:53:37Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k FreeFloor` → exit 0 · Ran 9 tests in 1.9s (1 jobs, 16 at a time; slowest: FreeFloor 1s; cpu 1.5 s) / OK [ran] [tree ddb780776fe5] [world c30dcdb9a4] (2026-11-22T15:53:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor 2>&1 | tail -30` → exit 0 · Ran 11 tests in 3.8s (1 jobs, 16 at a time; slowest: FreeFloor 1s; cpu 1.9 s) / OK [ran] [tree b765a76c6c88] [world c30dcdb9a4] (2026-11-22T15:59:37Z)
- (audit intent) `builder ran test_lanes -k FreeFloor (11), test_cargo_disk, test_cargo_lanes, test_disk_pressure incl NoRealDisk, test_left_out test_docs, test_run -k EnvClassified: green; FreeFloor red before the change` → pass: the lane cargo cap shrinks by the free-disk shortfall under a 15 GB floor; doctor, tidy and auto_prune name the shrunk cap and a short disk with nothing removable [tree d7047b87b3fb] (2026-11-22T16:03:32Z)
- (audit adversary) `sonnet reviewer read the prune loop and _lanes_root` → pass: walks only this project's own cargo-lanes folder; the hour and held rules are untouched under the floor; total < shortfall clamps the cap at 0, tested [tree d7047b87b3fb] (2026-11-22T16:03:32Z)
- (audit edge) `round 2: free read through the pinned lanes.disk_usage, shutil patches gone` → pass: an unreadable disk gives no shrink; 0 turns the floor off; explicit cap= callers read no disk [tree d7047b87b3fb] (2026-11-22T16:03:33Z)
- (audit operator) `checked cost` → pass: one disk_usage per prune, prune at most every 600 s per project [tree d7047b87b3fb] (2026-11-22T16:03:33Z)
- (audit maintainer) `read cargo_shortfall and cargo_effective_cap shared by prune and doctor` → pass: core helper is arithmetic only; gate-folder line left on the plain cap on purpose (shrinking it would remove the gate folder) [tree d7047b87b3fb] (2026-11-22T16:03:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FreeFloor` → exit 0 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: FreeFloor 1s; cpu 1.3 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:58:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0c8a90845)` → as recorded before the merge, after lane tip 0c8a90845 [tree 68409d29cc54] (2026-11-22T19:58:50Z)
## Log
- 2026-11-22T15:50:58Z created
- 2026-11-22T15:51:05Z set priority=urgent
- 2026-11-22T15:51:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5874.builder.md
- 2026-11-22T15:51:28Z focused
- 2026-11-22T15:51:28Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T15:55:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:01:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:13:52Z merged worktree-agent-a321c4b575b9f0c8b in merge train
- 2026-11-22T19:58:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:59:02Z done
- 2026-11-22T19:59:02Z land: close commit pending
- 2026-11-22T20:31:01Z committed f599821a0 (1 file)
- 2026-11-22T20:31:02Z land: close committed
- 2026-11-22T20:31:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a321c4b575b9f0c8b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5081 [FIX M, blocked, 3 steps] A new Rust builder lane is held while the disk is low and the lane cargo folders are over their cap with nothing prunable, naming what f…
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-4717 [PERFORMANCE M, done, 1 steps] PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds… — lesson: An env var the brief asks the bu…
- decision 2026-11-19: Hold T-5084 and other new builds: 117 finished lanes wait to land and the user asked to ease off so kith can finish; this session finishes merged-bu…
## Close fields
CHANGELOG: The lane cargo folders' cap shrinks by the shortfall when the state disk's free space is under a 15 GB floor (SAMPO_CARGO_FREE_FLOOR_BYTES overrides), so a nearly full disk no longer sits under a cap that is a tenth of its size (T-5874).
TITLE: Lane cargo cap reacts to free disk: shrinks by the shortfall under a 15 GB floor (T-5874)
LESSON: A cap defined as a share of total size never reacts to free space; a resource limit needs an input from the quantity actually running out, and tests must inject that figure instead of reading the real disk.
NUMBERS: none: a behaviour change with no measured metric.
DOCS: docs/map/files-lib-8.md
## Measurements
none: a behaviour change with no measured metric.
## Lessons
- A cap defined as a share of total size never reacts to free space; a resource limit needs an input from the quantity actually running out, and tests must inject that figure instead of reading the real disk.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_cargo_disk.py
- docs/map/files-lib-8.md
- plugin/tests/run.py
