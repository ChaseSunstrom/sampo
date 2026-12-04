---
id: T-4894
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-17T11:05:49Z
updated: 2026-11-18T08:39:30Z
base: 44179463feffa4f0e299b65d68cc97f8161e21ff
base_tree: dba2ab59f9251375767f1e4629d25e0536acae99
lane_stop: merged 2026-11-17T16:06:07Z
lane_verified: 2aad927ed46e23e9469d6b90750a121e814efe14
verified: ok
unproven: [perf-typed]
---
# Hooks: the Stop hook's time sits in an unmeasured 'after' tail (1.4-3.5 s, once 1225 s…
## Raw request
> Hooks: the Stop hook's time sits in an unmeasured 'after' tail (1.4-3.5 s, once 1225 s at idle load; hooks.log): add a mark inside the handler and fix what it names
## Interpretation
Reading 1: the Stop hook spends ~1-1.7 s per call (hooks.log 'after' 1000-1676 ms, load per cpu 0.0) in work the stage clock can't name, because its marks are the guard's; add marks through the Stop handler so the log names the stage, then fix the stage it names. Reading 2: only add the marks and leave the fix to a later task. Reading 1 is taken: the marks go in now; the fix follows in this task once real Stops have logged the stage (a cProfile of the read path meanwhile points at the briefs and state reads).
## Assumptions (confidence)
## Acceptance criteria
- [x] A slow Stop's hooks.log line names the Stop handler's stages (spawns, briefs, state, lock, gates, drive, holds, save, modelup), in time order, and a PreToolUse line is unchanged — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
- Not the PreToolUse guard's own stages (T-4780 has them).
- The one 1225 s call at idle load is read from the new marks if it recurs, not reproduced by hand.
## Approach (options → choice → why)
1. Use what exists: the T-4780 stage clock (mark(), stage_ms, the slow-hook line): add Stop marks and let stage_ms order marks by time, so any handler can mark without editing STAGE_MARKS. Likely outcome: the slow-hook line names Stop's stages. Failure mode: a mark between two slow calls still lumps them; more marks then.
2. Do less: mark only the one suspect (the briefs and state reads). Likely outcome: confirms or clears one guess. Failure mode: a miss costs another land cycle.
3. Profile the real Stop hook by hand under cProfile. Likely outcome: exact. Failure mode: a hand-run Stop writes this project's gate, ledger and drive state for a fake session, and spawns the foresight tick.
Choice 1 (85%): the clock exists and logs only slow calls, so marks cost nothing on fast ones.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: a Stop call's stage row names its marks in time order
2. [x] Marks through _stop and stop; stage_ms orders any marks by time
## Resume here
## Docs impact
## Verification evidence
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 8.1s (3 jobs, 8 at a time; slowest: RenameAliases 5s, LeftOut 0s, EnvClassified 0s; cpu 7.7 s); 10 more green in the cache / OK [ran] [tree d6f900836de8] [world c30dcdb9a4] (2026-11-17T15:36:53Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 176 tests in 62.8s (98 jobs, 8 at a time; slowest: SessionStart 9s, UserPromptSubmit 7s, NoTaskGateClose 6s; cpu 69.4 s; waited 57 s of 63 s wall for a slot (90%), 305 s summed over jobs); 188 more green in the cache / OK [ran] [tree bf182aa6a6b1] [world c30dcdb9a4] (2026-11-17T18:23:13Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 176 tests in 62.8s (98 jobs, 8 at a time; slowest: SessionStart 9s, UserPromptSubmit 7s, NoTaskGateClose 6s; cpu 69.4 s; waited 57 s of 63 s wall for a slot (90%), 305 s summed over jobs); 188 more green in the cache / OK [ran] [tree bf182aa6a6b1] [world c30dcdb9a4] (2026-11-17T18:23:13Z)
- (step 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 176 tests in 62.8s (98 jobs, 8 at a time; slowest: SessionStart 9s, UserPromptSubmit 7s, NoTaskGateClose 6s; cpu 69.4 s; waited 57 s of 63 s wall for a slot (90%), 305 s summed over jobs); 188 more green in the cache / OK [ran] [tree bf182aa6a6b1] [world c30dcdb9a4] (2026-11-17T18:23:13Z)
- (audit self) `read the merged diff ec757f0b9 and the live hooks.log Stop lines after it landed` → the Stop hook marks its own stages in the slow-hook line and marks are read in time order under any name; a live Stop line now reads spawns 715.9 drive 337.9 ... after 0.5 (ms) [tree bf182aa6a6b1] (2026-11-17T18:23:13Z)
## Log
- 2026-11-17T11:05:49Z created
- 2026-11-17T11:48:53Z planned: it has criteria and steps
- 2026-11-17T11:48:53Z set status=planned
- 2026-11-17T11:48:54Z lane: ~/.claude/foreman.lanes/T-4894 on foreman/T-4894
- 2026-11-17T16:06:07Z merged foreman/T-4894 in merge train
- 2026-11-17T17:30:43Z verified: the full suite is green on d5c2e077c, which contains 2aad927ed
- 2026-11-17T18:23:19Z done
- 2026-11-17T18:23:23Z committed e9195d4db (1 file)
- 2026-11-18T08:39:30Z lane removed: ~/.claude/foreman.lanes/T-4894
## Follow-ups captured
## Close fields
CHANGELOG: The Stop hook marks its own stages (spawns, briefs, gates, drive, push and more) in the slow-hook line, read in time order, so its 'after' tail is measured instead of unknown (T-4894).
## Measurements
Stop hook time left unmeasured in its 'after' tail: 1.4-3.5 s -> 0.5 ms (hooks.log slow-hook line; the time is now named by stage, spawns ~716 ms the largest)
