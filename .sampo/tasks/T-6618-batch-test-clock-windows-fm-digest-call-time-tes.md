---
id: T-6618
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_clock_windows.py, plugin/tests/test_critique.py, plugin/tests/test_affected_subprocess.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:39Z
updated: 2026-12-01T03:23:20Z
asked: derived
batch: [T-3167, T-3633, T-4242, T-4476, T-4499, T-5304, T-5340, T-6352]
inferred_deps: [T-3935, T-5960]
inferred_why: T-3935: named in its request; T-5960: named in its request
---
# Batch: test_clock_windows' fm digest call time…; test_critique.InABrowser hits its run.p…; The affected check's mod ste…
## Raw request
> T-3167: test_clock_windows' fm digest call times out under heavy parallel load (load 24-28 on 16 CPUs): give it a load-scaled timeout or a faster digest path (T-3140 noticed)
> T-3633: FIX: test_critique.InABrowser hits its run.py deadline (exit 124) at load ~70 (T-3296 lane run); find what it waits on and make it fast or give it its own budget
> T-4242: the affected check's mod step (claude plugin test) times out under load and fails the whole check with exit 124: give it its own budget and report it apart from the Python run (seen in T-4220's lane, load 40+)
> T-4476: The affected check that ends at its deadline under load reports a red exit 124 with 1114 classes not run: it should report incomplete, not failed (see T-4463)
> T-4499: a builder's own 'sampo check --affected' on a core.py change cannot finish under load (T-4492: exit 124, 1,543 classes not run, load 34-44, three full checks at once): builders' checks should take the same turn slots as lane checks (T-4491), or the builder brief should say to leave the full run to accept; also 'sampo lease drop' reported 0 dropped for claims the builder took
> T-5304: PreToolUse hook passes its 5 s fail-closed timeout under load, so commands are refused: kith hit '[command hook]: timed out; blocking' 29 times in 12 h on 2026-11-18 (load about 19 on 16 cores), this session 3 times. Today's PreToolUse hook_ms: p50 30 ms, p99 2.3 s, max 4.85 s logged (the timed-out ones are never logged), while guard_ms on the slow ones is 10 to 40 ms: the time is outside the guard, most likely _snapshot_note's 3 s working-tree read budget plus start-up and the note builders. Fix: one deadline for the whole hook under the timeout (snapshot and notes give way first, never the guard), and log a hook that ran out
> T-5340: The accept check's repo-shape classes miss three whole-repo scans a lane's own change breaks with no linked test naming them (test_core.LazyPatterns, test_hooks.StageClock, test_playbook_check.Repo): train 5 left out T-4951, T-3935 and T-4914 for them, a round each
> T-6352: Test fixtures that record a clean or affected run stamped with the current second and then commit race the accept's freshness rule (run time >= commit time): a second boundary between them makes the run stale and the test fails under load (T-5960's clean-accept flake); sweep test_lane_land and the other record-then-commit fixtures to record after the commit
## Interpretation
Reading 1: do T-3167, T-3633, T-4242, T-4476, T-4499, T-5304, T-5340, T-6352 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6618. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3167: test_clock_windows' fm digest call times out under heavy parallel load (load 24-28 on 16… works
- [ ] T-3633: test_critique.InABrowser hits its run.py deadline (exit 124) at load ~70 (T-3296 lane… works
- [ ] T-4242: The affected check's mod step (claude plugin test) times out under load and fails the… works
- [ ] T-4476: The affected check that ends at its deadline under load reports a red exit 124 with 1114… works
- [ ] T-4499: A builder's own 'sampo check --affected' on a core.py change cannot finish under load… works
- [ ] T-5304: PreToolUse hook passes its 5 s fail-closed timeout under load, so commands are refused:… works
- [ ] T-5340: core.REPO_SHAPE names test_core.LazyPatterns, test_hooks.StageClock and test_playbook_check.Repo, so the hold check runs them on every lane; a lane that adds a module-level re.compile to hooks.py, a note builder, or a playbook with no Use-when line is red at accept — verify with `python3 plugin/tests/run.py test_accept_shape test_core`
- [ ] T-6352: no fixture records a run before the commit it must cover — verify with `python3 plugin/tests/run.py test_suite_hygiene -k RecordAfterCommit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3167: test_clock_windows' fm digest call times out under heavy parallel load (load 24-28 on 16…  <- CURRENT
2. [ ] T-3633: test_critique.InABrowser hits its run.py deadline (exit 124) at load ~70 (T-3296 lane…
3. [ ] T-4242: The affected check's mod step (claude plugin test) times out under load and fails the…
4. [ ] T-4476: The affected check that ends at its deadline under load reports a red exit 124 with 1114…
5. [ ] T-4499: A builder's own 'sampo check --affected' on a core.py change cannot finish under load…
6. [ ] T-5304: PreToolUse hook passes its 5 s fail-closed timeout under load, so commands are refused:…
7. [ ] T-5340: failing test: a lane fixture adding a module-level pattern to hooks.py is red at its hold run (the class is in the held set)
8. [ ] T-5340: add the three classes to REPO_SHAPE; check the hold run's time stays bounded (LazyPatterns spawns one interpreter, StageClock one hook run, Repo one playbook scan)
9. [ ] T-6352: test-first: a hygiene scan for record-then-commit fixtures, red on trunk
10. [ ] T-6352: move each record after its commit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:39Z created
- 2026-12-01T03:23:20Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_clock_windows.py', 'plugin/tests/test_critique.py', 'plugin/tests/test_affected_subprocess.py']
## Follow-ups captured
