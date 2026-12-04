---
id: T-6737
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/serve.py, plugin/tests/test_claims.py, plugin/tests/test_serve.py, plugin/tests/test_evidence_quality.py, plugin/tests/test_run_cache.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:51Z
updated: 2026-12-01T03:31:08Z
asked: derived
batch: [T-4255, T-4394, T-4517, T-4574, T-5302, T-5689, T-6114, T-6410]
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
---
# Batch: A multi-line sampo task evidence call r…; FIX: sampo lease take reports a whole-f…; FIX: sampo task evidence --r…
## Raw request
> T-4255: FIX: a multi-line sampo task evidence call ran its second line as arguments (seen by the T-4239 builder): refuse an argument holding a newline followed by 'sampo ' or say how to pass several
> T-4394: FIX: sampo lease take reports a whole-file lease (T-4386's builder on smith.py, shown under the main session id) to a second builder editing other functions of the same file, so the second must take it with --warn; a builder's lease should be taken at the symbol level and shown under the builder, and a lane has no verb to wait on its own background job (noticed by T-4387's builder)
> T-4517: FIX: sampo task evidence --run on a module already green on the same code records 'Ran 0 tests… cached' as the evidence line; it should carry the count of the run it reuses. And a lane's test run that waits minutes for a slot under load prints nothing: say 'queued, N ahead' (T-4189's builder waited 870 s)
> T-4574: FIX: a lane's file leases expire in about 12 to 16 minutes while a builder's one test run can wait over an hour for a slot (6403 s on 2026-11-13, T-4571), so the leases lapse mid-wait; a lease should live while its lane's builder or test run is alive
> T-5302: sampo task evidence --run for a task with a lane runs in the caller's repo root: from the main checkout it ran trunk's code and recorded a wrong result for T-3699 (no test matches test_code_tui.Board; 34 trunk tests as criterion 6's proof). It should run in the task's lane (or refuse when the cwd is not the lane)
> T-5689: FIX: sampo task evidence for a task held by a lane runs its command in the main checkout when called from there, so it records the trunk's result as the lane's: T-5506's ran main's tree and failed on the very classes the lane fixed, and T-5511's recorded green on main's unchanged tree (a false green). Evidence for a lane-held task runs in its lane folder (or refuses, naming it); the same for task prove and check --evidence
> T-6114: FIX: two lanes' builders hold edit leases on the same test file at once (a local run and a Claude recover builder both on test_lanepilot_fix.py): the second builder's edit is refused and it stops unfinished; brief-time overlap should stack or queue the second lane, or the lease should name when it frees and the builder wait for it
> T-6410: FIX: sampo run stall watchdog: --parallel 2 sat 33 min in a futex wait (merge future or a lane session with no child) after T-5378; when no child and no log line for N min, name the wait, recover the lane, move on; test on a 500-task queue (split from T-6409)
## Interpretation
Reading 1: do T-4255, T-4394, T-4517, T-4574, T-5302, T-5689, T-6114, T-6410 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6737. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4255 multi-line evidence is stored whole — verify with `python3 plugin/tests/run.py test_evidence_quality -k MultiLine`
- [ ] T-4394 a whole-file lease covers the file and its tests — verify with `python3 plugin/tests/run.py test_claims -k WholeFile`
- [ ] T-4517 the cached Ran count matches the run — verify with `python3 plugin/tests/run.py test_run_cache -k RanCount`
- [ ] T-4574 an expired lease is released on the next claim — verify with `python3 plugin/tests/run.py test_claims -k LeaseExpiry`
- [ ] T-5302 evidence runs in the task worktree cwd — verify with `python3 plugin/tests/run.py test_evidence_quality -k Cwd`
- [ ] T-6114 a shared test-file lease is taken once — verify with `python3 plugin/tests/run.py test_claims -k SharedTestLease`
- [ ] T-6410 a stalled serve worker is restarted — verify with `python3 plugin/tests/run.py test_serve -k StallWatchdog`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one fix per member in the module that owns it, test-first in the module that covers it: test_evidence_quality for the multi-line evidence (T-4255) and the traceback-free cwd (T-5302, T-5689), test_claims for the whole-file lease (T-4394), the lease expiry (T-4574) and the shared test-file lease (T-6114), test_run_cache for the cached Ran count (T-4517), test_serve for the stall watchdog (T-6410). Likely outcome: seven small fixes in plugin/lib/sampo/claims.py, serve.py and the evidence code. 2) One lease rewrite covering T-4394, T-4574 and T-6114. Fails if: the rewrite changes which files two lanes may hold and lets two builders edit one file. 3) Do less: fix the evidence members (T-4255, T-5302, T-5689) and the cached count (T-4517) now, and leave the lease members to a separate task. Fails if: the lease members stay open and two lanes keep colliding on a shared test file. Choice 1 (70%): each member has its own test class, and the lease change stays inside claims.py where its one caller reads it.
## Risks and rollback
claims.py decides which lane may write a file: a too-wide lease blocks every builder, a too-narrow one lets two builders edit one file. The stall watchdog in serve.py restarts workers; a bad threshold kills healthy builds. The cached count must still count a fresh run. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Write the failing class for each member first, in the module named for it, and run only that class with -k  <- CURRENT
2. [ ] Fix the evidence members (T-4255, T-5302, T-5689) in the evidence code and the cached count (T-4517) in the run cache
3. [ ] Fix the lease members (T-4394, T-4574, T-6114) in plugin/lib/sampo/claims.py
4. [ ] Fix T-6410 in plugin/lib/sampo/serve.py, then run the seven criterion commands once together
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:51Z created
- 2026-12-01T03:31:08Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_claims.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_evidence_quality.py', 'plugin/tests/test_run_cache.py']
## Follow-ups captured
