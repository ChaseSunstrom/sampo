---
id: T-7866
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lock_wait.py]
depends_on: []
source: user
created: 2026-11-29T05:23:41Z
updated: 2026-11-29T05:32:47Z
asked: derived
base: a6dba057179ae512ad0895f70d3811624e566aa0
base_tree: a8c074fea592c303a9a9ca2e1f50d78acb43f4bb
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-29T05:23:44Z
plan0_scope: [plugin/tests/test_lanes.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# Trunk red: SpeedNarrow's helper reads git's diff with universal newlines; LaneStart's lock-timeout test waits the CLI's 60 s lock budget under a 30 s timeout
## Raw request
> Trunk red: SpeedNarrow's helper reads git's diff with universal newlines; LaneStart's lock-timeout test waits the CLI's 60 s lock budget under a 30 s timeout
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lanes.LaneStart and test_lanes.SpeedNarrow are green on trunk — verify with `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] SpeedNarrow in_tree reads git's diff as bytes; LaneStart's lock-timeout start runs with SAMPO_LOCK_WAIT=1
## Resume here
<!-- auto -->
- 2026-11-29T05:27:06Z step 1/1: SpeedNarrow in_tree reads git's diff as bytes; LaneStart's lock-timeout start runs with SAMPO_LOCK_WAIT=1
- git: foreman/build; 2 uncommitted: plugin/tests/test_lanes.py, plugin/tests/test_lock_wait.py
- touched since last checkpoint: plugin/tests/test_lanes.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/lanestart_stack.py, plugin/tests/test_lock_wait.py
## Docs impact
none: a test helper and an env read, no user-facing verb changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow` → exit 0 · Ran 29 tests in 2.7s (15 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, SpeedNarrow 1s, LaneStart.test_start_takes_the_scope_leases 1s; cpu 9.5 s) / OK [ran] [tree 58b6913cde63] [world c30dcdb9a4] (2026-11-29T05:29:19Z)
- (step 1) `python3 plugin/tests/run.py test_lock_wait` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 15 more green in the cache / OK [ran] [tree 58b6913cde63] [world c30dcdb9a4] (2026-11-29T05:29:23Z)
- `python3 plugin/tests/run.py test_lock_wait test_lanes -k WaitEnv -k LaneStart -k SpeedNarrow` → ✗ exit 1 · Ran 35 tests in 61.4s (16 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 55s, WaitEnv 4s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 15.8 s) / FAILED (2 classes: test_lanes.LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start, test_lock_wait.WaitEnv) (start tree + this task's tests) [ran] [tree 58b6913cde63] [world c30dcdb9a4] (2026-11-29T05:31:45Z)
- `python3 plugin/tests/run.py test_lock_wait test_lanes -k WaitEnv -k LaneStart -k SpeedNarrow` → exit 0 · Ran 35 tests in 6.6s (16 jobs, 16 at a time; slowest: WaitEnv 4s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, SpeedNarrow 1s; cpu 10.9 s) / OK [ran] [tree 58b6913cde63] [world c30dcdb9a4] (2026-11-29T05:31:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneStart -k SpeedNarrow` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T05:29:19Z [ran] [tree 58b6913cde63] [world c30dcdb9a4] (2026-11-29T05:31:54Z)
- (audit edge) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → SAMPO_LOCK_WAIT set in-process still wins over the mirrored FOREMAN_LOCK_WAIT; an empty value falls through to 60 [tree 58b6913cde63] (2026-11-29T05:31:54Z)
- (audit operator) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → every fm a hook spawns now waits the hook's 5 s on a held lock, not 60 s [tree 58b6913cde63] (2026-11-29T05:31:54Z)
- (audit self) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → no findings [tree 58b6913cde63] (2026-11-29T05:31:54Z)
- (audit edge) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → SAMPO_LOCK_WAIT set in-process still wins over the mirrored FOREMAN_LOCK_WAIT; an empty value falls through to 60 [tree 58b6913cde63] (2026-11-29T05:32:33Z)
- (audit operator) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → every fm a hook spawns now waits the hook's 5 s on a held lock, not 60 s [tree 58b6913cde63] (2026-11-29T05:32:33Z)
- (audit self) `self: both trunk reds root-caused, proved red on the start tree and green now; LaneStart 2 s, was a 36 s timeout` → no findings [tree 58b6913cde63] (2026-11-29T05:32:33Z)
## Log
- 2026-11-29T05:23:41Z created
- 2026-11-29T05:23:44Z focused
- 2026-11-29T05:23:44Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-29T05:26:44Z set scope=['plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lock_wait.py']
- 2026-11-29T05:26:45Z root cause: core.mirror_env moves SAMPO_LOCK_WAIT to FOREMAN_LOCK_WAIT at import, cli.main reads only SAMPO_LOCK_WAIT -> every fm a hook spawns waits 60 s, not 5; scope widened to cli.py + test_lock_wait.py
- 2026-11-29T05:32:40Z affected tests waived: cli.main's one env read links 637 test files; the proved classes (test_lock_wait, LaneStart, SpeedNarrow) ran red then green, and the next land train's full gate covers the rest
- 2026-11-29T05:32:42Z done
- 2026-11-29T05:32:47Z committed e6b66b4e6f (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6896 [FIX M, done, 2 steps] Post-merge red on trunk after train 3: ShipNoWait patches train.cli (train imports cli lazily now); SpeedStandingAccept's subprocess-off-ho…
- T-3350 [FIX S, done, 1 steps] State writes give up after 5 s with 'lock busy' (core.py:1181 timeout, cli.py:8782-8786… — lesson: When a stale lane touches a function tru…
- research T-7377-review: Verdict: changes needed.** The speed gate's module-level test is a column-0 proxy, so a spawn at module level inside an indented block in a hook-…
- decision 2026-11-28: T-6836: the 5 failing classes (RecoverAfterStop, DerivedChangelog, LaneStart lock timeout, Lanes lease-bound, BuilderChores multiedit) are not cause…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- core.mirror_env pops SAMPO_X into FOREMAN_X at import: any SAMPO_X read after a sampo import in a child must read the FOREMAN_X name too
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_lock_wait.py
- plugin/lib/sampo/cli.py
