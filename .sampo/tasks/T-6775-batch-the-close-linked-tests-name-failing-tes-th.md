---
id: T-6775
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/lib/fmsteward_gate.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/cpuforecast.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/selectproof.py, plugin/lib/sampo/steward_gate.py, plugin/lib/sampo/verbcpu.py, plugin/tests/test_close_first_failure.py, plugin/tests/test_cpu_forecast.py, plugin/tests/test_cpu_forecast_cli.py, plugin/tests/test_measure_cpu.py, plugin/tests/test_select_backtest.py, plugin/tests/test_status_cpu_rows.py, plugin/tests/test_steward_gate.py, plugin/tests/test_verb_cpu_rows.py]
depends_on: [T-4288, T-4988, T-5005, T-5012, T-5092, T-5100, T-5101, T-5105, T-5106, T-5107, T-5120, T-5121, T-5200, T-5202, T-5206]
source: user
created: 2026-11-26T01:51:11Z
updated: 2026-12-01T07:00:26Z
asked: derived
batch: [T-5102, T-5104, T-5108, T-5109, T-5113, T-5115, T-5116, T-5123]
---
# Batch: The close linked tests name failing tes…; The narrowed selection is replayed over…; CLI verbs record their own C…
## Raw request
> T-5102: Child c6 of T-4309 (Tests cost what changed): The close linked tests name failing tests from their first run record
> T-5104: Child b4 of T-4309 (Tests cost what changed): The narrowed selection is replayed over a month of red merges
> T-5108: Child verbcpu of T-4312 (Ten percent CPU at a hundred agents): CLI verbs record their own CPU
> T-5109: Child uirows of T-4312 (Ten percent CPU at a hundred agents): The status lines record their CPU
> T-5113: Child forecast of T-4312 (Ten percent CPU at a hundred agents): The CPU forecast: each line's share of the machine at N agents
> T-5115: Child forecastcli of T-4312 (Ten percent CPU at a hundred agents): sampo cpu forecast
> T-5116: Child measure of T-4312 (Ten percent CPU at a hundred agents): sampo measure cpu-at-100
> T-5123: Child gate of T-4315 (The steward): Steward gate pick: the gate head adds a review lens the rules miss, never removes one
## Interpretation
Reading 1: do T-5102, T-5104, T-5108, T-5109, T-5113, T-5115, T-5116, T-5123 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6775. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5102: a task finish whose linked tests fail on the first run and again on the flake rerun names each failing test with its first exception line from the first run record in its refusal and its close_affected event; a red first run that passes on the rerun is said flaky with the first run names; a sentinel stored check red twice keeps its first run names — verify with `python3 plugin/tests/run.py test_close_first_failure`
- [ ] T-5104: sampo check --affected --backtest DAYS replays the selection on each red post-merge verify and each lane a train left out for red tests in the window, prints one line per missed class with its merge, and exits 1 on any miss; a fixture whose selection misses a red class fails — verify with `python3 plugin/tests/run.py test_select_backtest`
- [ ] T-5108: a command-line verb call appends one verb_cpu row to cpu.jsonl with its verb words, id, cpu, kids and ms at exit, a refused verb too; an in-process main call (the hooks, bare sampo's inner calls) and complete write none; its children see SAMPO_VERB_ID, and a verb started under another names that id as under — verify with `python3 plugin/tests/run.py test_verb_cpu_rows`
- [ ] T-5109: one statusline call in ten and one subagent statusline call in ten append a line_cpu row with line, cpu and n 10 to cpu.jsonl, the other nine write nothing, and a failed write still prints the line — verify with `python3 plugin/tests/run.py test_status_cpu_rows`
- [ ] T-5113: from fixture hook_ms, subagent and tool rows in events.jsonl, hook_cpu, verb_cpu and line_cpu rows in cpu.jsonl and costs.jsonl rows, forecast gives each line's calls per agent-hour, CPU per call and % of the machine at 100 agents beside its allowance, ranked; a fast hook_ms row with no cpu takes the budget's estimate, marked; a test run under a verb's id counts once, to tests; a window longer than the rows is clipped and said — verify with `python3 plugin/tests/run.py test_cpu_forecast`
- [ ] T-5115: sampo cpu forecast with --agents, --max, --hours and --json prints the ranked lines and the total from fixture rows, exits 1 over --max and 0 under it, and sampo cpu show keeps --window as its sample seconds — verify with `python3 plugin/tests/run.py test_cpu_forecast_cli`
- [ ] T-5116: sampo measure cpu-at-100 prints the forecast's % of the machine at 100 agents over the window and exits 1 above --max or with no rows, and T-5005's two measures keep their ledger reader, minutes and verdicts — verify with `python3 plugin/tests/run.py test_measure_cpu test_measure`
- [ ] T-5123: with a planted audit history where adversary kept finding fixes on S tasks in one module, a live gate head makes sampo audit prep for a new S task there list adversary with its why; in shadow it only records the pick; a lens the floor requires is never removed; with no history the lens list equals the rules — verify with `python3 plugin/tests/run.py test_steward_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5102: stamp the first run in cli._close_affected and in the cmd_sentinel stored-check loop with core.new_run_id, pass run_id to core.run_command, and on a red first run read core.first_failures; the second run still decides a flake  <- CURRENT
2. [ ] T-5102: test a red then red close, a red then green close, a stored check red twice, and a first run that left no record (the output blocks)
3. [ ] T-5104: plugin/lib/sampo/selectproof.py reads the postmerge records (red, reverted, with their red classes) and the land_train left-out reasons in the window; for each merge it adds a scratch worktree at the merge (c.scratch_tree, as pm_verify does) and calls cli.affected there since its first parent, running no test; the run-cache records are today, said once as the replay limit
4. [ ] T-5104: the flag on sampo check and one summary line: red merges, classes, missed
5. [ ] T-5108: write test_verb_cpu_rows, then verbcpu.start and record around the command-line call in cli.main, its finally writing the row
6. [ ] T-5109: write test_status_cpu_rows with the sample pinned by a test knob, then the sampled append through proccpu in both scripts
7. [ ] T-5113: write test_cpu_forecast on a temp state dir, then cpuforecast.rows, agent_hours and forecast
8. [ ] T-5115: write test_cpu_forecast_cli on a temp state dir, then the forecast action in cmd_cpu and its flags in the cpu parser
9. [ ] T-5116: write test_measure_cpu with fixture rows, then a reader and a unit on each MEASURES row and the cpu-at-100 row reading cpuforecast.forecast
10. [ ] T-5123: plugin/lib/sampo/steward_gate.py: one audit-LENS head per lens over task text, type, tier and changed paths; pick(p, brief, files, diff) -> lenses to add with the why, live per lens through models.live(p, steward-audit-LENS); run(p, args) shows the pick for a task id
11. [ ] T-5123: plugin/lib/sampo/cli.py: audit prep (the lenses line beside c.sensitive and c.ui_paths) unions the live pick in, after the rules, never removing one
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:11Z created
## Follow-ups captured
- [ ] FEATURE: regain takes the project lock for a pipeline task with no run record in either window; under a busy lock it waits ~6 s and logs gain_failed (measure.py regain, from T-5736) (f-f879837d discovered)
