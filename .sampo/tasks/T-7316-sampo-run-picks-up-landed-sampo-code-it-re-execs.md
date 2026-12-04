---
id: T-7316
type: FIX
tier: M
status: dropped
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T10:52:25Z
updated: 2026-11-27T16:02:26Z
asked: derived
---
# sampo run picks up landed Sampo code: it re-execs when trunk's plugin/lib changed, adopting its live workers, so a landed runner fix applies at once
## Raw request
> sampo run picks up landed Sampo code: it re-execs when trunk's plugin/lib changed, adopting its live workers, so a landed runner fix applies at once
## Interpretation
Reading 1 (chosen): T-7188 (the no-scope fix) landed 04:40 but the runner started 04:11 kept its old code, holding 223 tasks as 'no scope' with 7 of 16 slots free until a hand restart at 04:52; a restart kills its workers (control-group kill), so the runner should reload itself and adopt the workers. Reading 2 (ruled out): restart the unit from the land's end; it kills every running builder session each land.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a runner pass that sees git's plugin/lib tree differ from the one it started on re-execs (os.execv, the same argv) and the new process counts each still-running worker's lane as running (by its recorded pid) until it exits, never resuming it twice — verify with `python3 plugin/tests/run.py test_serve -k CodeReload`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test_serve CodeReload: red tests (tree change triggers exec; a live recorded worker pid is adopted as running, not resumed; a dead one is a kept lane)  <- CURRENT
2. [ ] serve: record each worker's pid and lane in the run state; the pass compares the plugin/lib tree id; exec; adoption on start
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:52:25Z created
- 2026-11-27T16:02:26Z dropped: duplicate of T-7360 (same re-exec of sampo run on landed code); T-7360 should adopt live workers across the re-exec as T-7316 asked
## Follow-ups captured
