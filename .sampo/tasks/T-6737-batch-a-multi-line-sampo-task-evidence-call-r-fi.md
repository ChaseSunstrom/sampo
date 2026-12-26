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
inferred_deps: []
---
# Batch: A multi-line sampo task evidence call r…; FIX: sampo lease take reports a whole-f…; FIX: sampo task evidence --r…
## Raw request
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
