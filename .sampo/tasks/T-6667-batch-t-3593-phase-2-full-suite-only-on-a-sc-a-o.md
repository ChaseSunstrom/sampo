---
id: T-6667
type: PERFORMANCE
tier: M
status: blocked
priority: urgent
scope: [.github/workflows/test.yml]
depends_on: []
source: followup
created: 2026-11-26T01:50:14Z
updated: 2026-11-27T07:25:14Z
asked: derived
batch: [T-3604, T-3913, T-3924, T-4248, T-4555, T-5742, T-5743, T-6398]
plan_verify: [python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))", python3 run.py -k smoke]
builder_model: haiku
base_note: Calibration: this plan states Choice 62% where PERFORMANCE M closes (177) held on the first finish 95% of the time: 33 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: T-3593 phase 2: full suite only on a sc…; A one-test run (run.py -k X) waits up t…; Each lane merge inside a tra…
## Raw request
> T-3604: T-3593 phase 2: full suite only on a schedule when the machine is idle (nightly or load under N), every other run trusts the coverage cache; the train records CPU-s per merged lane (subreaper rusage of its gate runs) so the 10% target is tracked, not guessed
> T-3913: A one-test run (run.py -k X) waits up to ~100 s for a machine-wide CPU slot at load 27 while its own work is 1-3 s of CPU; a run of one or two tests should take a slot without queueing behind full suites (or the pool should rank short runs first)
> T-3924: Each lane merge inside a train waits up to 60 s for the machine's load to fall under 1.5 per CPU (fm lane merge: waiting for the machine's load), 8 minutes per train of 8 at load 30, though a git merge is light; the train's one gate run is what the load gate should guard, not each merge
> T-4248: the load gate (no new lane over 1.5 per CPU) reads the 1-minute load average, which lags a finished burst by minutes and counts sleepers: at 04:46 it refused a lane at 26.9 while the CPU was 70% idle and /proc/pressure/cpu avg10 was 0.4; read CPU pressure (avg10) or the run queue instead, keep the load average only as a fallback where PSI is missing
> T-4555: PERF: a test run's deadline counts the time it waits for a CPU slot, so a run ends 'at its deadline' with classes never started (2026-11-12: exit 124 after 527 s waiting, zero tests run; a hold check with two classes not run after 52 min). T-4536 bounded small runs' waits only; for large runs start the deadline when the first slot is granted, with a separate cap on the wait that the caller's timeout knows about
> T-5742: the train judges each lane's holds (guard replay, private scan, self-change gate) 4 at a time, not one by one: a 55-lane live train spent about 18 min on serial holds at about 20 s a lane
> T-5743: A land's closes run each lane's criteria commands on trunk serially (verify 80-370 s on some): a live land runs the landed lanes' verify commands N at a time before the serial finishes, so each finish reuses its pass
> T-6398: PERF: sampo lane verify ran the whole suite already at nice 10 for 30+ min on 2026-11-25 (347 unverified merges): load 30-35 on 16 cores, the suite's own sampo/hook/forkcli children 11 cores, so the desktop and live sessions crawled and the user asked why the CPU is pegged. Verify runs at nice 19 and idle IO, sizes its workers to free cores (the load gate) rather than to the core count, and per batch of merges runs only the tests the merged files reach (the full suite once a night).
## Interpretation
Reading 1: do T-3604, T-3913, T-3924, T-4248, T-4555, T-5742, T-5743, T-6398 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6667. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3604: T-3593 phase 2: full suite only on a schedule when the machine is idle (nightly or load… works — verify with `grep -qE '^  schedule:' .github/workflows/test.yml && python3 plugin/tests/run.py -k full_suite_on_schedule`
- [ ] T-3913: A one-test run (run.py -k X) waits up to ~100 s for a machine-wide CPU slot at load 27… works — verify with `python3 plugin/tests/run.py -k one_test_takes_slot`
- [ ] T-3924: Each lane merge inside a train waits up to 60 s for the machine's load to fall under 1.5… works — verify with `python3 plugin/tests/run.py -k merge_skips_load_wait`
- [ ] T-4248: The load gate (no new lane over 1.5 per CPU) reads the 1-minute load average, which lags… works — verify with `python3 plugin/tests/run.py -k load_gate_reads_pressure`
- [ ] T-4555: PERF: a test run's deadline counts the time it waits for a CPU slot, so a run ends 'at… works — verify with `python3 plugin/tests/run.py -k deadline_starts_at_slot`
- [ ] T-5742: The train judges each lane's holds (guard replay, private scan, self-change gate) 4 at a… works — verify with `python3 plugin/tests/run.py -k holds_run_four_wide`
- [ ] T-5743: A land's closes run each lane's criteria commands on trunk serially (verify 80-370 s on… works — verify with `python3 plugin/tests/run.py -k land_criteria_four_wide`
- [ ] T-6398: Sampo lane verify ran the whole suite already at nice 10 for 30+ min on 2026-11-25 (347… works — verify with `python3 plugin/tests/run.py -k verify_runs_nice_19`
## Non-goals
## Approach (options → choice → why)
1) One lane, the eight members as steps in brief order, one gate run and one review at close: fails if a step is red at close and bisecting inside one lane is slow; likely outcome: one builder touches core.py, run.py, cpu.py, lanes.py, big.py and test.yml (about five files), and its context fills before step 6.
2) Three lanes by file cluster, landed as one train: (a) T-4248, T-3924, T-3913, T-4555 in core.py, run.py, cpu.py; (b) T-5742, T-5743 in lanes.py, big.py; (c) T-6398, T-3604 in the verify path and test.yml: fails if the clusters share cpu.py and core.py helpers so the train merge conflicts; likely outcome: one conflict in cpu.py, resolved once by fm-resolver.
3) Eight single-item lanes, each landed by its own train: fails if each one pays a full gate run; likely outcome: eight gate runs for one batch, about 8x the gate cost, against the 10x-cheaper goal.
4) Use what exists: keep the run.py cpu_slot queue and its small-run and express-slot rules (run.py:238, 247); read CPU pressure from doctor.py:144 (PSI_CPU) instead of a new reader; change only the gaps that are measured: fails if a gap is patched without first reproducing it, which rewrites a queue that already works.
5) Do less: ship T-4248 and T-6398 only, the two with a named cause (1-minute load lags a burst; verify at nice 10), and capture the other six: fails if the batch is the eight-item ask, since six stay open and the CPU share stays untracked.
Choice 1 (62%): one lane matches the brief own reading (one plan, one gate, one review, one commit), so it keeps the cost goal; option 2 overlaps on cpu.py, so its train costs a conflict; option 3 costs eight gates; option 5 leaves six asks open. Option 4 rule applies inside option 1: reuse the existing slot queue and change only reproduced gaps. Switch to option 2 with sampo batch if steps 1 or 2 stay red after three attempts each.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3604: T-3593 phase 2: full suite only on a schedule when the machine is idle (nightly or load…  <- CURRENT
2. [ ] T-3913: A one-test run (run.py -k X) waits up to ~100 s for a machine-wide CPU slot at load 27…
3. [ ] T-3924: Each lane merge inside a train waits up to 60 s for the machine's load to fall under 1.5…
4. [ ] T-4248: The load gate (no new lane over 1.5 per CPU) reads the 1-minute load average, which lags…
5. [ ] T-4555: PERF: a test run's deadline counts the time it waits for a CPU slot, so a run ends 'at…
6. [ ] T-5742: The train judges each lane's holds (guard replay, private scan, self-change gate) 4 at a…
7. [ ] T-5743: A land's closes run each lane's criteria commands on trunk serially (verify 80-370 s on…
8. [ ] T-6398: Sampo lane verify ran the whole suite already at nice 10 for 30+ min on 2026-11-25 (347…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:14Z created
- 2026-11-27T04:55:34Z set priority=urgent
- 2026-11-27T07:21:03Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T07:21:08Z lane: ~/.claude/foreman.lanes/T-6667 on foreman/T-6667
- 2026-11-27T07:23:48Z criterion 1 verify: `` → `python3 -c "import yaml; y=yaml.safe_load(open(".github/workflows/test.yml")); assert "schedule" in (y.get("on") or y.get(True))" && python3 plugin/tests/run.py -k full_suite_on_schedule`
- 2026-11-27T07:23:52Z criterion 1 verify: `python3 -c "import yaml; y=yaml.safe_load(open(".github/workflows/test.yml")); assert "schedule" in (y.get("on") or y.get(True))" && python3 plugin/tests/run.py -k full_suite_on_schedule` → `grep -qE '^  schedule:' .github/workflows/test.yml && python3 plugin/tests/run.py -k full_suite_on_schedule`
- 2026-11-27T07:24:09Z criterion 2 verify: `` → `python3 plugin/tests/run.py -k one_test_takes_slot`
- 2026-11-27T07:24:10Z criterion 3 verify: `` → `python3 plugin/tests/run.py -k merge_skips_load_wait`
- 2026-11-27T07:24:11Z criterion 4 verify: `` → `python3 plugin/tests/run.py -k load_gate_reads_pressure`
- 2026-11-27T07:24:12Z criterion 5 verify: `` → `python3 plugin/tests/run.py -k deadline_starts_at_slot`
- 2026-11-27T07:24:13Z criterion 6 verify: `` → `python3 plugin/tests/run.py -k holds_run_four_wide`
- 2026-11-27T07:24:15Z criterion 7 verify: `` → `python3 plugin/tests/run.py -k land_criteria_four_wide`
- 2026-11-27T07:24:16Z criterion 8 verify: `` → `python3 plugin/tests/run.py -k verify_runs_nice_19`
- 2026-11-27T07:25:01Z blocked: Plan gate stuck on one item: a cold rival read is required (choice 62% under the 80% bar for this sensitive scope). Approach and all 8 criteria verify commands are recorded and pass the plan gate. The read cannot start from inside the lane: sampo second rival T-6667 is a non-plan command, and the lane-start hook denies every such Bash call, so it is never run and the background spawn reports it as a command, not as started. Also: scope is .github/workflows/test.yml only, but the work touches core.py, run.py, cpu.py, lanes.py, big.py; widen it when the plan passes. To resume: run sampo second rival T-6667 outside the lane hook (or fix the background spawn in lanes.py _rival_spawn), then sampo lane start T-6667.
- 2026-11-27T07:25:14Z lane removed: ~/.claude/foreman.lanes/T-6667
## Follow-ups captured
