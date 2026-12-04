---
id: T-8307
type: SECURITY
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/lib/sampo/trials.py, plugin/tests/test_train.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: user
created: 2026-11-29T23:25:39Z
updated: 2026-12-03T05:40:38Z
asked: derived
batch: [T-6325, T-7335]
plan_verify: [python3 -m pytest plugin/tests/test_lanes.py -q, python3 -m pytest plugin/tests/test_train.py -q, python3 -m pytest plugin/tests/test_trials.py -q]
lane_branch: foreman/T-8307
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-29T23:26:43Z
plan0_scope: [plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/lib/sampo/trials.py]
builder_model: sonnet
review_tree: b6d63904aa40
changes_asked: aa8613622bf2d36ae
changes_asked_at: 2026-11-30T00:11:45Z
changes_asked_tree: b59f4a9227fd
run_kept: ~/.claude/foreman.lanes/T-8307
resume_why: its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9775
---
# Batch: Trial merges run from the main checkout…; SECURITY: train.py:1223 _read_map opens…
## Raw request
> T-6325: Trial merges run from the main checkout still execute the repo's merge drivers (a .gitattributes merge= attribute): train.py:664, lanes.py:7046, selfgate.py:89 and lane_preview.py:40. Route each through the driver-emptying path T-6303 uses (_g / core._DRIVEN_READS); and check the lane-side merge-tree callers (lanes.py ~6382, ~6730), where an emptied driver must report a conflict, never resolve it silently
> T-7335: SECURITY: train.py:1223 _read_map opens the map after an isfile check only; a FIFO swapped in during the window blocks the gate forever. Open with O_NOFOLLOW|O_NONBLOCK and refuse non-regular files after fstat, as T-6328 did in claude.py:318 (siblings: lib.py:1285, selfgate.py:216, smith.py:7224, smith.py:10881)
## Interpretation
T-6325: a trial merge (git merge-tree) run from the main checkout or a lane runs the repo's merge drivers (.gitattributes merge= + merge.<name>.driver), so a driver can resolve a conflict silently (driver true) or write files. Route every trial merge through core.lane_call (drivers emptied; a driver reports as a conflict, sampo-map kept as the one driver a trial needs). T-7335: train._read_map opens a map file after an isfile check only; a FIFO swapped in blocks the gate forever. Open with O_NONBLOCK, refuse a non-regular file after fstat.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6325: no trial merge or merge-tree in train, lanes, selfgate or lane_preview runs a repo merge driver, and a driver-attributed conflict is still reported as a conflict — verify with `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers`
- [ ] T-7335: SECURITY: train.py:1223 _read_map opens the map after an isfile check only; a FIFO… works
## Non-goals
## Approach (options → choice → why)
1) core.driver_args: every non-sampo merge driver is 'false' (conflict), sampo-map keeps mapmerge.command(); core._git always empties drivers for merge-tree (_ALWAYS_DRIVEN). 2) train._trial wraps the three train trial merges (_clash, _merge_status, _fold) through lane_call; selfgate._landed uses lane_call. 3) train._read_map: O_NONBLOCK, then fstat S_ISREG before reading (test MapFifoRefused, red then green). Siblings lib.py, selfgate keyfile, smith.py are a follow-up task, not this one.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-6325: test-first: NoMergeDrivers red on trunk (a driver writing a marker file runs)
2. [x] T-6325: route the four main-checkout callers through the driver-emptying path; check the lane-side merge-tree conflict detection with an emptied driver
3. [x] T-7335: SECURITY: train.py:1223 _read_map opens the map after an isfile check only; a FIFO…
## Resume here
<!-- auto -->
- 2026-11-30T00:10:18Z step 1/3: T-6325: test-first: NoMergeDrivers red on trunk (a driver writing a marker file runs)
- git: foreman/T-8307; 6 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_train.py, plugin/lib/sampo/train.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers` → ✗ exit 1 · Ran 7 tests in 3.2s (2 jobs, 16 at a time; slowest: NoMergeDrivers 1s, NoMergeDrivers 0s; cpu 1.8 s) / FAILED (2 classes: test_lanes.NoMergeDrivers, test_train.NoMergeDrivers) [ran] [tree 4e9bcb8ea3cf] [world c30dcdb9a4] (2026-11-29T23:28:56Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers 2>&1 | tail -30` → ✗ exit 1 · Ran 7 tests in 3.1s (2 jobs, 16 at a time; slowest: NoMergeDrivers 1s, NoMergeDrivers 0s; cpu 1.9 s) / FAILED (1 classes: test_lanes.NoMergeDrivers) [ran] [tree 057ddb093909] [world c30dcdb9a4] (2026-11-29T23:29:33Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers 2>&1 | tail -4` → exit 0 · Ran 7 tests in 2.2s (2 jobs, 16 at a time; slowest: NoMergeDrivers 1s, NoMergeDrivers 0s; cpu 1.8 s) / OK [ran] [tree 4df09af2b999] [world c30dcdb9a4] (2026-11-29T23:29:46Z)
- (step 3) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers 2>&1 | tail -4` → exit 0 · Ran 7 tests in 2.2s (2 jobs, 16 at a time; slowest: NoMergeDrivers 1s, NoMergeDrivers 0s; cpu 1.8 s) / OK [ran] [tree 4df09af2b999] [world c30dcdb9a4] (2026-11-29T23:29:46Z)
- (step 2) `python3 plugin/tests/run.py test_train test_lanes test_lanepilot_fix -k NoMergeDrivers -k DriverNames -k MapFifoRefused` → exit 0 · Ran 20 tests in 6.5s (4 jobs, 16 at a time; slowest: DriverNames 4s, NoMergeDrivers 0s, MapFifoRefused 0s; cpu 5.1 s) / OK [ran] [tree b59f4a9227fd] [world c30dcdb9a4] (2026-11-29T23:57:31Z)
- (step 3) `python3 plugin/tests/run.py test_train -k MapFifoRefused` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: MapFifoRefused 0s; cpu 1.4 s) / OK [ran] [tree b59f4a9227fd] [world c30dcdb9a4] (2026-11-29T23:57:37Z)
- (step 1) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers` → exit 0 · Ran 8 tests in 2.9s (2 jobs, 7 at a time; slowest: NoMergeDrivers 1s, NoMergeDrivers 0s; cpu 1.7 s) / OK [ran] [tree 1d94d586d474] [world c30dcdb9a4] (2026-11-30T00:38:03Z)
- (step 3) `python3 plugin/tests/run.py test_train -k MapFifoRefused` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: MapFifoRefused 2s; cpu 2.0 s) / OK [ran] [tree b6d63904aa40] [world c30dcdb9a4] (2026-11-30T21:33:59Z)
- (step 2) `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers` → exit 0 · Ran 9 tests in 100.9s (2 jobs, 16 at a time; slowest: NoMergeDrivers 65s, NoMergeDrivers 64s; cpu 6.6 s; waited 32 s of 101 s wall for a slot (32%), 65 s summed over jobs) / OK [ran] [tree b6d63904aa40] [world c30dcdb9a4] (2026-11-30T21:35:43Z)
## Log
- 2026-11-29T23:25:39Z created
- 2026-11-29T23:26:41Z lane: ~/.claude/foreman.lanes/T-8307 on foreman/T-8307
- 2026-11-29T23:26:43Z focused
- 2026-11-29T23:26:43Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-29T23:27:02Z focused
- 2026-11-29T23:28:45Z scope: + plugin/tests/test_train.py, plugin/tests/test_lanes.py: test-first NoMergeDrivers for T-6325 (red on trunk)
- 2026-11-29T23:28:49Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/trials.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T23:29:21Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/trials.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py']
- 2026-11-29T23:29:22Z scope: + core.py: merge-tree always driver-emptied, merge driver false (T-6325 fix; lane-side conflict must report)
- 2026-11-29T23:42:59Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/trials.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-29T23:57:11Z set tier=M
- 2026-11-29T23:57:37Z pre-existing: test_lane_train Covered/Train map tests and test_lanepilot ExceptionLines fail identically on base 6f55c5dc8d lib files (checked by swapping the lib files to base, not by stash); not caused by T-6325
- 2026-11-30T00:12:39Z NUMBERS: git config listing (lane_call's driver list) per trial merge: 1.5 ms (20 calls 31 ms, before: none); merge-tree itself unchanged
- 2026-12-02T00:29:47Z blocked: its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:32:46Z lane removed: ~/.claude/foreman.lanes/T-8307 (branch foreman/T-8307 kept: not merged)
- 2026-12-03T05:34:14Z unblocked
- 2026-12-03T05:40:38Z planning pass: fill refused: T-8307 is planned, not captured or planned and never started: nothing written
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6325 [SECURITY S, planned, 2 steps] Trial merges run from the main checkout still execute the repo's merge drivers (a .gitattributes merge= attribute): train.py:664, l…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
