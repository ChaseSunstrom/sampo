---
id: T-3585
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/core.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-07T03:07:48Z
updated: 2026-11-07T12:56:13Z
base: 3c4c98c8b01e50ee57859c2d94e095b7c57e40aa
base_tree: 861a4f7ef03ceef00600c9ad5d4a7e99a05ce73d
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T03:18:59Z
plan0_scope: []
lane_stop: merged 2026-11-07T07:08:37Z
lane_verified: 029879a42cf5f7f46290e945e063c8c6665893e7
verified: strong
unproven: [perf-typed]
---
# finished_lanes (core.py) re-runs 3 git calls per lane (~250 git processes at 83 lanes,…
## Raw request
> PERFORMANCE: finished_lanes (core.py) re-runs 3 git calls per lane (~250 git processes at 83 lanes, ~3 s wall) every time its 60 s cache expires, on whichever hook or fm next comes first (seen in UserPromptSubmit and fm ui profiles on a copy of the real state, T-3573): key the cache per lane on its HEAD/index mtimes instead of a 60 s TTL over the whole set
## Interpretation
Reading 1 (chosen): cut the git processes finished_lanes spawns per refresh by batching the per-lane questions and caching each lane's answer on its HEAD sha + main's sha, with output identical. Reading 2 (ruled out): only lengthen or restructure the 60 s TTL — the refresh would still spawn ~250 git processes, which is what pins the CPU.
## Assumptions (confidence)
## Acceptance criteria
- [x] the batched finished_lanes returns the same ids as the per-lane version on a fixture repo with lanes ahead/merged/dirty/young, and spawns at most 3 + candidate git calls — verify with `nice -n 10 python3 plugin/tests/run.py test_finished_lanes_batch`
## Non-goals
## Approach (options → choice → why)
1) do less: a longer TTL only — likely outcome: rarer but identical 250-spawn bursts; fails if: any merge or new lane (key change) still triggers the full burst. 2) use what exists: the repo's _git runner and the existing finished.json cache, extended with a per-lane map — likely outcome: reuse, no new module. 3) cache keyed on HEAD/index mtimes — fails if: a file is edited or created without touching the index (status changes, mtimes don't), so the answer goes stale. 4) batch: one 'git worktree list --porcelain' for every lane's HEAD sha, one 'git log --no-walk' for uncached commit times, one 'git rev-list <tips> ^base' for which tips are ahead, per-lane cache keyed on sha+base; status --porcelain only for lanes passing quiet+ahead, TTL-cached as before — likely outcome: ≤3 + candidates spawns, 0 for unchanged lanes within TTL; fails if: a lane isn't in main's worktree list (then the old per-lane calls run for it). Choice 4 (85%), built on 2: same answers, bounded git spawns.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: fixture repo with several lanes; compare against the old per-lane logic and count git spawns
2. [x] batch finished_lanes: worktree list + log --no-walk + rev-list, per-lane sha cache
3. [x] measure git spawns and CPU per call on the real repo before and after
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_finished_lanes_batch` → ✗ exit 1 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s) / FAILED (1 classes: test_finished_lanes_batch.FinishedLanesBatch) [ran] [tree 10522da79461] [world 2f1906870a] (2026-11-07T03:24:24Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_finished_lanes_batch test_lanes test_lane_stall` → exit 0 · Ran 221 tests in 85.3s (184 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit [ran] [tree 1628d8d16e43] [world 2f1906870a] (2026-11-07T03:28:09Z)
- (step 3) `nice -n 10 python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3585/measure.py ~/.claude/foreman.lanes/T-3585 30 1e-9` → exit 0 · first: 84 finished (ids hash -3698058674996663563), git spawns 91 {'rev-parse': 1, 'worktree': 1, 'log': 1, 'status': 88}, cpu git 2.31s self 0.05s, wall 4.22s / second (same lanes): 84 finished (ids [ran] [tree 1628d8d16e43] [world 2f1906870a] (2026-11-07T03:30:20Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 302ab7ec8c8f] (2026-11-07T12:55:42Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_finished_lanes_batch` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s) / OK [ran] [tree 302ab7ec8c8f] [world 2f1906870a] (2026-11-07T12:55:47Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_finished_lanes_batch` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s) / OK [ran] [tree 302ab7ec8c8f] [world 2f1906870a] (2026-11-07T12:55:47Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 302ab7ec8c8f] (2026-11-07T12:55:47Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 302ab7ec8c8f] (2026-11-07T12:55:47Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 302ab7ec8c8f] (2026-11-07T12:55:47Z)
## Log
- 2026-11-07T03:07:48Z created
- 2026-11-07T03:18:34Z planned: it has criteria and steps
- 2026-11-07T03:18:41Z lane: ~/.claude/foreman.lanes/T-3585 on foreman/T-3585
- 2026-11-07T03:18:57Z focused
- 2026-11-07T03:18:59Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T07:08:37Z merged foreman/T-3585 in merge train
- 2026-11-07T07:37:42Z verified: the full suite is green on 029879a42
- 2026-11-07T12:55:41Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/core.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_lanes.py']
- 2026-11-07T12:55:42Z scope: widened at merge to the reviewed lane's own diff (029879a42), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T12:56:08Z done
- 2026-11-07T12:56:11Z committed 2e0b11523 (1 file)
- 2026-11-07T12:56:13Z lane removed: ~/.claude/foreman.lanes/T-3585; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3580 [FEATURE M, active, 4 steps] PERFORMANCE fm ui (biggest live CPU cost, measured 2026-11-06): the UI pane runs fm ui…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state
- T-3542 [PERFORMANCE M, active, 3 steps] The Sampo UI's fm ui --json starts about every 3 s and uses most of a core each time…
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
## Measurements
git processes per expired-cache refresh at 84 lanes: 261 → 2 (unchanged lanes) / 91 (first refresh); git CPU 2.63 s → 0.01 s / 2.30 s; wall 6.4 s → 0.07 s
## Lessons
- A poller that asks git per item should batch what one git call can answer and key each item's answer on what can change it (tip sha, index stat), not on a timer over the whole set.
## Plan gaps
- failed first: step 1 failing test: fixture repo with several lanes; compare against the old per-lane logic and count git…
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/core.py
- plugin/tests/test_finished_lanes_batch.py
- plugin/tests/test_lanes.py
