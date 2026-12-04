---
id: T-6380
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-6231]
source: user
created: 2026-11-25T10:39:48Z
updated: 2026-12-03T04:34:22Z
asked: derived
---
# T-6231 follow-ups after its round cap: (1) one code-change watch: take the stamp at import as before (or at process start) and retire train.CodeWatch's duplicate, one _code_stamp name; (2) run.py's proc_facts copy fails closed like lanes.py when the own mount namespace is unreadable, and lane removal still lists those leftovers in its note instead of an empty kept; (3) end_procs' fail-closed rule tests a flag, not identity with kill_other; (4) the non-/proc path caches one lsof table per call; (5) the criterion runs test_lanes's stamp tests
## Raw request
> T-6231 follow-ups after its round cap: (1) one code-change watch: take the stamp at import as before (or at process start) and retire train.CodeWatch's duplicate, one _code_stamp name; (2) run.py's proc_facts copy fails closed like lanes.py when the own mount namespace is unreadable, and lane removal still lists those leftovers in its note instead of an empty kept; (3) end_procs' fail-closed rule tests a flag, not identity with kill_other; (4) the non-/proc path caches one lsof table per call; (5) the criterion runs test_lanes's stamp tests
## Interpretation
Reading 1 (chosen): five independent follow-ups left by T-6231 after its round cap, one fix each, all small and in planning order: (1) one code-change stamp: train.CodeWatch takes its stamp at import (_BOOT_STAMP) already, and doctor._code_stamp is a different function (a content hash of one file); the duplicate to retire is the module-level train._code_stamp name used by CodeWatch; (2) plugin/tests/run.py proc_facts (line 3074) must fail closed when its own mount namespace is unreadable, as lanes.proc_facts does (lanes.py line 300+, mine = None then every pid is treated as another namespace); the lane removal note must still list those leftovers instead of an empty kept; (3) lanes.end_procs (line 453) gates kill_other on `ok is None` as a flag: it should test identity (kill is killsafe.kill_other) with ok, not a flag, so a caller passing a different kill with ok=None is not silently unguarded; (4) lanes.py _lsof_paths and the non-/proc path of the ownership check (line 433-436) run one lsof per pid per call: cache one lsof table per call so a sweep over N pids costs one lsof; (5) the criterion's stamp tests live in plugin/tests/test_train.py (class methods test_code_stamp_*), not test_lanes, so the criterion must point there. Ruled out: a rewrite of the stamp itself; the stamp semantics are correct (T-5735, T-6231) and only the duplicate name moves.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the five follow-ups each have a test that fails without them — verify with `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover`
## Non-goals
## Approach (options → choice → why)
1) use what exists: each follow-up has a neighbour that already does the right thing (lanes.proc_facts fails closed; end_procs already has the kill_other guard; _BOOT_STAMP already reads at import). One small test-first change per follow-up, each with a red test in its own class, and the criterion's suites run per fix. Fails if: a fix changes an observable note text a test pins (the lane removal note), so that test is updated in the same step. Likely outcome: five small commits, no behaviour change on the /proc path. 2) a shared helper module for the proc reads, used by run.py and lanes.py. Fails if: run.py must run alone (its comment at line 2984 says a second copy because the file must run standalone), so a shared import breaks the standalone install. 3) do less: leave run.py as a copy and fix only lanes.py. Fails if: follow-up two is named explicitly, so it stays unfixed. Choice 1 (80%): option 1, with the lsof table cached in a dict local to one call, keyed by uid and read once when the first pid asks; that cache fails only if a caller loops across time, which one removal does not do. Rejected: options 2 and 3.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: one failing test per follow-up: test_train CodeStamp (one stamp name, CodeWatch reads the at-import value), test_lanes leftover_procs (run.py proc_facts with an unreadable mount namespace returns None or fails closed; removal note lists leftovers), test_lanes EndProcsIdentity (kill_other with ok=None signals nothing, identity not flag), test_lanes LsofOnce (N pids cost one lsof call)  <- CURRENT
2. [ ] Fix (1): in plugin/lib/sampo/train.py remove the duplicate _code_stamp name in favour of the one CodeWatch reads; keep _BOOT_STAMP read at import; green test_train -k CodeStamp
3. [ ] Fix (2) and (3): in plugin/tests/run.py proc_facts fail closed when mine is None (same=False for every pid), and in plugin/lib/sampo/lanes.py end_procs test `kill is killsafe.kill_other` identity with ok, not the ok-is-None flag; keep the removal note listing leftovers
4. [ ] Fix (4): in plugin/lib/sampo/lanes.py the non-/proc path of the ownership check and _lsof_paths read one lsof table per call, reused for every pid in that call
5. [ ] Green the five criteria suites and the existing test_lanes and test_train classes to confirm no regression in the /proc path
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover` → exit 0 · Ran 1 tests in 6.0s (1 jobs, 14 at a time; slowest: ReturnedUnheld 1s; cpu 1.7 s) / OK [ran] [tree 204167cc03ba] [world c30dcdb9a4] (2026-12-02T10:43:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: ReturnedUnheld 1s; cpu 1.8 s) / OK [ran] [tree 204167cc03ba] [world c30dcdb9a4] (2026-12-02T10:45:46Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: ReturnedUnheld 3s; cpu 1.8 s) / OK [ran] [tree bf17d3161766] [world c30dcdb9a4] (2026-12-02T10:55:53Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: ReturnedUnheld 1s; cpu 1.7 s) / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T04:32:38Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CodeStamp && python3 plugin/tests/run.py test_lanes -k leftover` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: ReturnedUnheld 1s; cpu 1.7 s) / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T04:34:22Z)
## Log
- 2026-11-25T10:39:48Z created
## Follow-ups captured
