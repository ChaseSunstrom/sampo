---
id: T-6776
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/benchtb.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/proccpu.py, plugin/lib/sampo/selfaware.py, plugin/native/DECISIONS.json, plugin/tests/bench_hooks.py, plugin/tests/fixtures/hook_payloads.json, plugin/tests/forkcli.py, plugin/tests/run.py, plugin/tests/speed_promises.py, plugin/tests/test_express_drive.py, plugin/tests/test_hook_cpu_budgets.py, plugin/tests/test_hook_cpu_rows.py, plugin/tests/test_purpose_hook_jobs.py, plugin/tests/test_run_spawn_gate.py, plugin/tests/test_run_spawns.py, plugin/tests/test_rust_candidates.py, plugin/tests/test_verb_budgets.py]
depends_on: [T-4137, T-5023, T-5024, T-5028, T-5030, T-5088, T-5098, T-5105, T-5111, T-5113, T-5119, T-5135]
source: user
created: 2026-11-26T01:51:11Z
updated: 2026-11-26T01:51:11Z
asked: derived
batch: [T-5106, T-5107, T-5110, T-5112, T-5114, T-5117, T-5139, T-5193]
---
# Batch: Hook calls record their own CPU; Test runs count the processes they start; Every hot verb holds a speed promise;…
## Raw request
> T-5106: Child proccpu of T-4312 (Ten percent CPU at a hundred agents): Hook calls record their own CPU
> T-5107: Child spawns of T-4312 (Ten percent CPU at a hundred agents): Test runs count the processes they start
> T-5110: Child verbgate of T-4312 (Ten percent CPU at a hundred agents): Every hot verb holds a speed promise
> T-5112: Child fanoutgate of T-4312 (Ten percent CPU at a hundred agents): The merge gate holds each class's process count to its baseline
> T-5114: Child hookgate of T-4312 (Ten percent CPU at a hundred agents): Each high-rate hook event holds a CPU ceiling at merge
> T-5117: Child rustrows of T-4312 (Ten percent CPU at a hundred agents): Each hot path over its allowance has a Rust decision with its numbers
> T-5139: Child h3c of T-4316 (Hands): Self-checks, hooks and the SWE and terminal benches name their model jobs
> T-5193: Child drive of T-4310 (The express lane): The drive starts express work first, past the unmerged cap
## Interpretation
Reading 1: do T-5106, T-5107, T-5110, T-5112, T-5114, T-5117, T-5139, T-5193 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6776. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5106: a PreToolUse call's hook_ms row carries cpu, a PostToolUse call writes one hook_cpu row with event, tool and cpu to cpu.jsonl and no new row to events.jsonl, cpu.jsonl past its cap rotates to cpu.jsonl.1 and a reader reads both, and the doctor SLO and friction read the same rows as before — verify with `python3 plugin/tests/run.py test_hook_cpu_rows`
- [ ] T-5107: a class that runs three git calls and two fm calls reports spawns with git 3 and fm 2 in its run record and closing line, a Popen that spawns through posix_spawn counts once, git started inside a forked fm call counts to that class, and each run appends one costs.jsonl row with cpu_s, spawns and the SAMPO_VERB_ID it ran under — verify with `python3 plugin/tests/run.py test_run_spawns`
- [ ] T-5110: PROMISES holds a row for every verb in cpu_budget.json hot_verbs (task set, lane list, task evidence, lease take, outline among them), and a hot verb with no row fails the test naming it — verify with `python3 plugin/tests/run.py test_verb_budgets`
- [ ] T-5112: the train's baseline keeps each class's spawns beside its CPU, a lane that raises a class over 2x and +20 processes is left out with the numbers, and a class under the margin passes — verify with `python3 plugin/tests/run.py test_run_spawn_gate`
- [ ] T-5114: the bench times PreToolUse Bash through hooks/fast and PostToolUse Read and Bash, each event's CPU p50 is held to its ratio to bare python with its allowance printed beside, and an over-ratio event fails in two windows naming it — verify with `python3 plugin/tests/run.py test_hook_cpu_budgets`
- [ ] T-5117: every forecast line over its allowance in the fixture has a DECISIONS.json row, and rows for PostToolUse Read, Grep and Glob, PreToolUse Bash (T-3915) and the fast launcher's checks carry python and native ms, an estimate marked — verify with `python3 plugin/tests/run.py test_rust_candidates`
- [ ] T-5139: with a complete stub that records each call, the selfaware and hooks model calls send their job's purpose and pick through moonscale's picker for it, the SWE and terminal bench runs send code, and none goes to a profile whose avoid names its purpose — verify with `python3 plugin/tests/run.py test_purpose_hook_jobs`
- [ ] T-5193: with the unmerged cap reached the drive offers a planned S PERFORMANCE task ahead of an earlier ordinary one and tells it sampo lane brief, while an ordinary task still gets no lane — verify with `python3 plugin/tests/run.py test_express_drive`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5106: write test_hook_cpu_rows, then proccpu.own_cpu_ms, kids_cpu_ms, append and its rotation, then the cpu field and the hook_cpu rows in hooks.run  <- CURRENT
2. [ ] T-5107: write test_run_spawns, then the audit-hook counter in the class boot and in forkcli workers, summed per class beside its CPU file
3. [ ] T-5107: put cpu_s and spawns in the run record and closing line, and append the costs.jsonl row with its 14-day prune
4. [ ] T-5110: write test_verb_budgets, then measured rows with headroom for the missing hot verbs in a scratch project, and the CPU seconds the new rows add to a Live run printed
5. [ ] T-5112: write test_run_spawn_gate, then spawns in the T-3757 baseline record and its comparison
6. [ ] T-5114: write test_hook_cpu_budgets with a fake timer, then the fixtures, the fast entry and the CPU ratios in bench_hooks
7. [ ] T-5114: add the Live class that runs those events in the suite the train runs, reusing speed_promises' two windows and the runner factor by import, and printing the CPU seconds it adds
8. [ ] T-5117: write test_rust_candidates, then the rows from the forecast's ranking and the hook bench's numbers
9. [ ] T-5139: test first with stub profiles and a recording complete
10. [ ] T-5139: purpose at each call site
11. [ ] T-5193: hooks.py lanes_free takes an optional candidate and skips the unmerged cap for an express one (the builders cap, economy and host strain still hold); _side_work tries express candidates first, in queue order, and judges each with its own lanes_free; the _start_how call in the drive passes the offer
12. [ ] T-5193: tests in plugin/tests/test_express_drive.py, built like test_drive_side.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:11Z created
## Follow-ups captured
