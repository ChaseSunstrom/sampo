---
id: T-5901
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5900]
source: discovered
created: 2026-11-22T17:37:08Z
updated: 2026-11-30T02:48:11Z
asked: derived
done_in: T-6827
---
# Test and verify commands Sampo runs live in their own user+pid namespace, so no test, stub or bug can signal the user's session (kill -1, pkill, killpg)
## Raw request
> Test and verify commands Sampo runs live in their own user+pid namespace, so no test, stub or bug can signal the user's session (kill -1, pkill, killpg)
## Interpretation
1) Isolate every test/verify command so signals can't escape (chosen: makes the whole class impossible for any repo, not just Python stubs). 2) Only the in-process refusal of T-5900 (ruled out: shell tests, pkill -f patterns and other languages' tests bypass a Python wrapper).
## Assumptions (confidence)
## Acceptance criteria
- [ ] run.py test workers run inside unshare --user --pid --fork --map-current-user --mount-proc when the kernel allows it; a test that calls os.kill(-1, 0) inside sees ESRCH, and a sentinel process outside survives a kill(-1, SIGKILL) from a test — verify with `python3 plugin/tests/run.py test_run_isolation`
- [ ] verify commands Sampo runs for any repo (sampo check gates, task evidence --run, train gate runs) get the same namespace, with a one-line note and the old behaviour where namespaces are unavailable — verify with `python3 plugin/tests/run.py test_run_isolation`
- [ ] Sampo verbs that read live pids of the real state (leases, the land, locks) never run inside the namespace, so a pid outside is never judged dead; a test proves a lease holder outside is still seen alive — verify with `python3 plugin/tests/run.py test_run_isolation`
## Non-goals
## Approach (options → choice → why)
1) unshare user+pid+mount-proc around test workers and verify commands. fails if: a wrapped command needs to see or signal outside pids (real-state sampo verbs: keep them out). 2) Use what exists: systemd-run --user --scope per run. fails if: kill(-1) from inside a scope still reaches every user process. 3) Do less: only run.py workers. fails if: other repos' gates and shell tests keep the hole. Choice 1 (80%): one wrapper closes the class for every repo; rival read on the real-state risk.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Probe once per boot (cached) whether unshare --user --pid works; wrap run.py's worker launch in it; test with an outside sentinel process  <- CURRENT
2. [ ] Wrap the verify-command runner(s) for gates, evidence and train runs the same way; keep exit codes, output and timeouts unchanged; note the fallback
3. [ ] Audit which wrapped commands call sampo verbs on real state and keep those outside (or pass through); test a lease holder outside stays alive
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T17:37:08Z created
- 2026-11-26T01:51:40Z batched into T-6827
- 2026-11-30T02:48:11Z done in T-6827 (batch)
## Follow-ups captured
