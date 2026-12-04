---
id: T-9806
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_core.py, plugin/tests/test_train.py, plugin/tests/test_exam.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/tests/test_docs.py, plugin/tests/test_louhi.py, plugin/tests/test_rename_aliases.py, MASTER.md, plugin/tests/forkcli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-12-02T00:45:59Z
updated: 2026-12-02T00:45:59Z
asked: derived
deferred_from: T-6649
inferred_deps: [T-6649]
inferred_why: T-6649: named in its request
---
# Review findings left on T-6649 after its fix rounds
## Raw request
> The lane pilot accepted T-6649 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/louhi.py:5105 T-4871 asks that a killed sampo exam run kill its fm code scenario child, but the else branch's bench.kill_live() (louhi.py:5110-5111) only signals pids in bench._LIVE, which holds claude sessions only. The fm code child is started at louhi.py:4371 with 
> - intent: LOW plugin/tests/test_live.py:399 The T-4871 else-branch test mocks bench.kill_live and checks only that it was called, so it passes while the fm code child survives. The acceptance command test_exam -k KillGroup covers only the claude session branch (plugin/tests/test_exam.py:2855-2899), so
> - adversary: MEDIUM plugin/lib/sampo/louhi.py:5105 In the non-session branch, a stop does not kill the fm code scenario children and does not stop queued scenarios: bench.kill_live() reaches only the claude sessions that bench._turn registered in _LIVE, one() (louhi.py:5063-5082) never reads bench.STO
> - adversary: LOW plugin/lib/sampo/core.py:2189 kill_tree calls int(pid) before any guard, so a None or non-int stub pid raises TypeError although its docstring says it never raises; kill_group returned False for the same input, and _run_bash (core.py:3419) and _wait_echoed call kill_tree inside the Ti
> - edge: MEDIUM plugin/lib/sampo/louhi.py:5105 On the fm code path (not SESSIONS, not local), a SIGTERM to the exam run while _pool runs raises KeyboardInterrupt in the main thread, but _pool (louhi.py:3392-3394) is a with-ThreadPoolExecutor(8) whose exit waits for every queued scenario, and the else b
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T00:45:59Z created
## Follow-ups captured
