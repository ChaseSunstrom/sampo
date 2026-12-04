---
id: T-6703
type: PERFORMANCE
tier: M
status: blocked
priority: urgent
scope: [plugin/tests/test_code.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:34Z
updated: 2026-11-26T02:46:04Z
asked: derived
batch: [T-3939, T-4180, T-4259, T-4463, T-4534, T-4878, T-5438, T-6575]
builder_model: haiku
base: a186b5b2e490b62f2fd7041d0b98c990e3fb0df3
base_tree: 4b9b6c5642ceef94149b414d4c37be83c39acdb6
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-26T02:41:51Z
plan0_scope: [plugin/tests/test_code.py]
paused_tree: 4b9b6c5642ceef94149b414d4c37be83c39acdb6
---
# Batch: The affected check of a hub-file change…; Sampo check --affected for a change to …; Three near-full suite runs r…
## Raw request
> T-3939: The affected check of a hub-file change can't finish under load: lanes.py selects 269 test modules (T-3280's builder: exit 124, 1349 classes reported failed), cli.py/core.py similar; a builder's affected check should run the classes that reach the changed functions (the T-3593 coverage map at function level, or the direct test file plus callers' tests) and leave the full set to the train gate, which already runs it
> T-4180: PERF: sampo check --affected for a change to fmguard.py takes over 180 s (180 test modules), so every builder iteration on the guard waits minutes: narrow the affected selection for hub files by symbol (noticed by the T-4138 and T-4143 builders)
> T-4259: PERF: three near-full suite runs ran at once on 16 cores (a train gate, a lane's affected check after a core.py change, the ambient run), load 31, each several times slower and the ambient run timing out (exit 124): a run whose selection is most of the suite should reuse another live run's results for the same tree-and-test content hash and wait for classes already running elsewhere instead of running them again (programme 1, milestone 3)
> T-4463: PERF: the affected check on a hub change (cli.py, core.py, hooks.py) lists about 408 test modules and hit its deadline three times on a loaded host (3,303, then 1,080, then 653 classes not run, T-4223 lane 2026-11-12): each retry makes progress from the cache but a lane waits hours; the deadline should scale with the classes left and the host's load, or the check should hand over to the train's gate
> T-4534: PERF: a lane's affected check runs every test linked to a changed file; a change to hooks.py or smith.py links nearly the whole suite (26 to 45 min under an 8-core cap, 2026-11-12). Link by changed symbol where the map has it (sampo affected symbols exist), with the train's full gate as the backstop, and measure misses against a month of red merges before trusting it
> T-4878: test_code takes 7-15 min under load because most of its classes run fm code as a subprocess; an in-process path for the Search class (and other pure-logic classes) would cut each builder round and lane check
> T-5438: test_bench as a whole passes a 560 s run deadline under load (T-3365 builder hit exit 124 several times): split the class so a lane check runs it in one go
> T-6575: PERFORMANCE: a close's affected-test selection and its 'too many to run' refusal use the file import graph (lanes.py/cli.py edits select 60-83% of 614 test files, 4-6k recorded s) while run.py's cache already knows which classes ran each function (T-3603). Select and size the affected set from the function-level run cache, so a body-only change picks only the classes that ran the changed functions; the train gate (106 min for 7 lanes) uses the same selection
## Interpretation
Reading 1: do T-3939, T-4180, T-4259, T-4463, T-4534, T-4878, T-5438, T-6575 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6703. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3939: The affected check of a hub-file change can't finish under load: lanes.py selects 269… works
- [ ] T-4180: Sampo check --affected for a change to fmguard.py takes over 180 s (180 test modules),… works
- [ ] T-4259: Three near-full suite runs ran at once on 16 cores (a train gate, a lane's affected… works
- [ ] T-4463: PERF: the affected check on a hub change (cli.py, core.py, hooks.py) lists about 408… works
- [ ] T-4534: PERF: a lane's affected check runs every test linked to a changed file; a change to… works
- [ ] T-4878: test_code takes 7-15 min under load because most of its classes run fm code as a… works
- [ ] T-5438: test_bench as a whole passes a 560 s run deadline under load (T-3365 builder hit exit… works
- [ ] T-6575: A close's affected-test selection and its 'too many to run' refusal use the file import… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/tests/test_exam.py, docs/map/files-lib-4.md, plugin/tests/test_smith_keep_flaky.py.
## Execution prompt
## Steps
1. [ ] T-3939: The affected check of a hub-file change can't finish under load: lanes.py selects 269…  <- CURRENT
2. [ ] T-4180: Sampo check --affected for a change to fmguard.py takes over 180 s (180 test modules),…
3. [ ] T-4259: Three near-full suite runs ran at once on 16 cores (a train gate, a lane's affected…
4. [ ] T-4463: PERF: the affected check on a hub change (cli.py, core.py, hooks.py) lists about 408…
5. [ ] T-4534: PERF: a lane's affected check runs every test linked to a changed file; a change to…
6. [ ] T-4878: test_code takes 7-15 min under load because most of its classes run fm code as a…
7. [ ] T-5438: test_bench as a whole passes a 560 s run deadline under load (T-3365 builder hit exit…
8. [ ] T-6575: A close's affected-test selection and its 'too many to run' refusal use the file import…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:34Z created
- 2026-11-26T02:41:42Z lane: ~/.claude/foreman.lanes/T-6703 on foreman/T-6703
- 2026-11-26T02:41:51Z focused
- 2026-11-26T02:41:51Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-26T02:41:57Z focused
- 2026-11-26T02:43:07Z scope: a temporary probe test (plugin/tests/test_probe_t6703.py), deleted before close; measures the affected selection for one cli.py edit
- 2026-11-26T02:45:51Z measured: a body edit to cli.py _class_ids selects 92 test modules (run cache 83, hub symbol 14, rule 7, changed test 1; 6.5 s, selection only, nothing run)
- 2026-11-26T02:45:54Z blocked: Not finishable as one lane: the batch bundles 8 perf items that change how the affected set is chosen (cli.py affected/_hub_tests/ran_tests, run.py class ids, the train deadline, test_code, test_bench). Each one changes which tests a close or a train runs, so each needs its own miss measurement against recent red merges (T-4534's own condition), not one lane. Measured: a body edit to cli.py _class_ids selects 92 test modules, 83 of them from the run cache, so narrowing by function is the lever, but its precision is unproven. The lane scope (plugin/tests/test_code.py) also excludes the code that needs changing. Next: split into one task per item, each with its approach and miss study; T-4878 (in-process Search) and T-5438 (split test_bench) are self-contained test changes and can go first.
- 2026-11-26T02:46:04Z lane removed: ~/.claude/foreman.lanes/T-6703
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-6739 [PERFORMANCE L, planned, 10 steps] Batch: PERF: an edit in a lane starts the ambi…; PERF: stacked lanes (each branch built …; PERF: sampo lane land retrie…
- T-6667 [PERFORMANCE M, planned, 8 steps] Batch: T-3593 phase 2: full suite only on a sc…; A one-test run (run.py -k X) waits up t…; Each lane merge inside a tra…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
