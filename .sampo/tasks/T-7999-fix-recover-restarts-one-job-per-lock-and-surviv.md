---
id: T-7999
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/recover.py, plugin/tests/test_recover.py]
depends_on: []
source: user
created: 2026-11-29T10:54:50Z
updated: 2026-11-30T19:23:36Z
asked: derived
base: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:54:59Z
plan0_scope: []
predict_noted: 2026-11-29T12:42:41Z
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-11-30T07:16:28Z
returned_tip: 27c472d219aabf2ef15930bd2ee849fce90cdee4
review_tree: de07ed0bc0f9
reviewed_tip: 27c472d219aabf2ef15930bd2ee849fce90cdee4
accepted_tip: 27c472d219aabf2ef15930bd2ee849fce90cdee4
accepted_at: 1796023155.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T08:58:46Z
---
# FIX: recover restarts one job per lock and survives an out-of-range pid (review of T-7793)
## Raw request
> FIX: recover restarts one job per lock and survives an out-of-range pid (review of T-7793)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] one restart per project lock, the newest; a record with an out-of-range pid does not raise — verify with `python3 -m unittest plugin.tests.test_recover`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] key LOCK_GROUP kinds by their lock; catch OverflowError in _alive; add a test for the big pid
## Resume here
<!-- auto -->
- 2026-11-30T00:08:53Z steps 1/1 done
- git: foreman/build; 0 uncommitted
- failures met: terminated timeout 0 fm lane brief t-0 0>&0 | tail -0 | cut -c0-0; rmdir: failed to remove 'trader-recovery': directory not empty; 0:0:0:0 refused: the test failed in the scratch tree: no failing class named (exit -0) (t…
## Docs impact
## Verification evidence
- (step 1) `python3 ~/.claude/foreman.lanes/T-7793/plugin/tests/run.py test_recover` → exit 0 · Ran 12 tests in 29.9s (6 jobs, 16 at a time; slowest: LaneRecovery 2s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 29.1 s); 128 more green in the cache / OK [ran] [tree 046abe56f4c0] [world c30dcdb9a4] [rewound] (2026-11-29T14:05:00Z)
- (step 1) `python3 -m unittest plugin.tests.test_recover` → exit 0 · Ran 135 tests in 59.8s (33 jobs, 16 at a time; slowest: Cause 6s, RemoveTakesTheLockFirst 5s, Recover 3s; cpu 60.5 s; waited 9 s of 60 s wall for a slot (16%), 96 s summed over jobs) / OK [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:13:50Z)
- `python3 -m unittest plugin.tests.test_recover.Recover.test_an_out_of_range_pid_is_not_alive_and_does_not_raise plugin.tests.test_recover.Recover.test_each_project_lock_restarts_its_own_newest_job` → exit 0 · Ran 2 tests in 35.9s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 32.2 s) / OK (start tree + this task's tests) [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:15:15Z)
- `python3 -m unittest plugin.tests.test_recover.Recover.test_an_out_of_range_pid_is_not_alive_and_does_not_raise plugin.tests.test_recover.Recover.test_each_project_lock_restarts_its_own_newest_job` → exit 0 · Ran 0 tests in 27.5s (0 jobs, 16 at a time; slowest: ; cpu 26.3 s); 21 more green in the cache / OK [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:15:15Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recover` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:13:50Z [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:15:55Z)
- (audit self) `self checklist: scope (recover.py, test_recover.py only), edges: out-of-range pid (2**70) and reused pid, lock groups run/train/ship one per project, newest kept; red→green verified by hand on the pre-fix commit` → no findings [tree d274528be06d] (2026-11-30T07:15:55Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recover` → exit 0 · Ran 64 tests in 138.2s (24 jobs, 16 at a time; slowest: Recover 2s, LaneRecovery 2s, StuckRevert 1s; cpu 51.8 s; waited 103 s of 138 s wall for a slot (74%), 985 s summed over jobs; left free slots to others: a priority run 4 s of 138 s wall); 71 more green in the cache / OK [ran] [tree de07ed0bc0f98dbe2d59809bf443120035a34f1e] [world c30dcdb9a4] (2026-11-30T07:18:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree de07ed0bc0f9] (2026-11-30T07:19:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree de07ed0bc0f9] (2026-11-30T07:19:11Z)
## Log
- 2026-11-29T10:54:50Z created
- 2026-11-29T10:54:59Z focused
- 2026-11-29T10:54:59Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-30T00:09:09Z paused: focus moved to T-8475
- 2026-11-30T02:48:54Z planning pass: scope plugin/lib/sampo/recover.py, plugin/tests/test_recover.py
- 2026-11-30T07:12:01Z lane: ~/.claude/foreman.lanes/T-7999 on foreman/T-7999
- 2026-11-30T07:12:01Z focused
- 2026-11-30T07:12:14Z rewind: the working files (tree d274528be06d) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T07:15:39Z follow-ups settled: f-5e7bb40b captured T-8701
- 2026-11-30T07:15:59Z done
- 2026-11-30T07:16:08Z committed 7429bfa0b9 (1 file)
- 2026-11-30T07:16:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:58:46Z merged foreman/T-7999 in merge train
- 2026-11-30T19:23:36Z lane removed: ~/.claude/foreman.lanes/T-7999
## Follow-ups captured
- [captured T-8701] FIX: suite hygiene red on the base: test_fast_equiv.py:740 Own(Passthrough), test_recover.py:118 Recover(RecoverFixture), test_recover.py:864 StuckRevert(RecoverFixture) inherit test_ methods without a 'reruns:' docstring (T-3815 check) (f-5e7bb40b discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-7061 [FEATURE S, done, 3 steps] Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) r…
- T-3926 [FEATURE M, done, 4 steps] sampo safe: one command puts everything in a safe state before a machine restart, and the next session picks it all back up — lesson: A…
- T-7051 [FEATURE M, blocked, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs eve…
- decision 2026-11-27: T-7060 deferred LOWs: journal read keeps its newest 2000 lines per poll; a FIFO source; pid reuse in --land-pid; the runner restart stays in T-7061 …
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/recover.py, plugin/tests/test_recover.py; re-ground the plan against them before editing
## Regression test
red→green by hand: at a65da5dd9b^ (pre-fix recover.py) test_each_project_lock_restarts_its_own_newest_job FAILS (lists [['ship']] not run/train/ship) and test_an_out_of_range_pid_is_not_alive_and_does_not_raise ERRORS (OverflowError); with the fix both pass (test_recover: Ran 70 tests, OK). sampo task prove cannot show it: the start tree (base bd3f3c2a07) already holds the fix.
