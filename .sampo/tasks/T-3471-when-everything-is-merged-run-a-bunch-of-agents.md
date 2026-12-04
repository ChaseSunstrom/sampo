---
id: T-3471
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T17:00:43Z
updated: 2026-12-03T19:01:58Z
---
# When everything is merged: run a bunch of agents and reviewers on how to speed up every…
## Raw request
> When everything is merged: run a bunch of agents and reviewers on how to speed up every Sampo process and make it more efficient, so everything is much much faster (user, 2026-11-06). One agent per process, each measuring before proposing: landing (train, finish, prove), the test suite, per-tool-call hooks, the drive and Stop hook, ship, the builder lifecycle, criteria and precheck, post-merge verify, Kalevala and tower rounds, moons and cards on local models (GPU use), the Ward, state I/O over ~300k files, session-start context and token cost, reviews and audits, model routing; then a skeptic pass on each finding; the survivors become ranked tasks with their measured gain
## Interpretation
Reading 1 (chosen): the lasting product of the request is a per-process timing baseline, a new `sampo measure process-times` report that reads the ledger and hook log Sampo already writes and prints, for each named process (landing, ship, pilot review, builder lifecycle, per-tool-call hooks, and a row for each process with no timing event yet), its count, median, p90 and total seconds in a window, ranked slowest first. It gives the one-agent-per-process pass something measured to start from ('each measuring before proposing') and lets a later pass show before/after. The agent and skeptic fan-out itself is run by the existing sampo:ideas / brainstorm flow on top of that table, so it is not new code. Reading 2 (ruled out): build an orchestrator verb that spawns ~14 agents and a skeptic pass; ruled out because sampo ideas, fm-recon and the lane builders already do fan-out and ranked-task capture, and 'when everything is merged' is a timing choice for running it, not a feature to code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A class ProcessTimes in plugin/tests/test_measure.py passes: with hand-written land_train, ship_done and pilot_done events in a scratch project, `sampo measure process-times --json` lists each process with count, median and p90 seconds, ranked slowest median first, and a process with no events appears as unmeasured instead of being dropped — verify with `python3 plugin/tests/run.py test_measure -k ProcessTimes`
- [ ] process-times takes no --max or --min (refused with a usage error like cpu-per-lane) and rejects a --window of 0 or below — verify with `python3 plugin/tests/run.py test_measure -k ProcessTimesArgs`
- [ ] Each row carries a `pass` brief for its one agent (name the process, its measured median as the baseline, 'measure before proposing') that ends with the skeptic instruction (try to refute each finding; keep only survivors as ranked tasks with their measured gain), so the per-process agent pass and the skeptic pass start from the table — verify with `python3 plugin/tests/run.py test_measure -k ProcessTimesPass`
- [ ] On the real ledger the verb exits 0 and prints at least landing, ship and pilot review with a count above 0 — verify with `sampo measure process-times --window 30 --json`
## Non-goals
## Approach (options → choice → why)
Option 1: one new measure `process-times` in plugin/lib/sampo/measure.py: a PROCESSES registry (name -> reader over ledger events or the hooks log, returning seconds), a report function returning rows sorted by median desc, wired into cmd_measure as a report like cpu-per-lane (no --max/--min), text and --json output; processes with no timing source print as 'unmeasured: <missing event>' so the gap is visible. likely outcome: small, test-first, about 150 lines, one file plus its test class. Option 2: use-what-exists: tell the user to run sampo measure accept-to-live, accept-to-pushed, cpu-per-lane and read hooks.log by hand. likely outcome: no code, but only two of the fourteen processes have a number and nothing ranks them. Option 3: do-less: only add a hooks.log reader as one more measure name. fails if: the request names landing, ship, builders, prove and verify too, so one row leaves the table without the rest to compare against. Option 4: add new timing events to every process first (finish, prove, precheck, post-merge verify, Ward, state I/O), then report. fails if: it touches many subsystems and hot paths in one task and slows them (each event is a ledger write on a hook path); better as follow-up tasks per process once the table shows which are slow. Choice 1 (70%): the report over existing data is cheap, general, honest about gaps, and the missing rows become the ranked follow-ups the request asks for.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing ProcessTimes and ProcessTimesArgs classes in plugin/tests/test_measure.py (red: the name is unregistered)  <- CURRENT
2. [ ] In plugin/lib/sampo/measure.py add the PROCESSES registry with readers for landing (land_train seconds), ship (ship_done end minus start), pilot review (pilot_done seconds), builder lifecycle (lane_new to task_done per task) and hooks (hooks.log total ms), and an unmeasured row for each requested process with no timing event
3. [ ] Add process_times() returning ranked rows (each with its `pass` brief ending in the skeptic instruction; add a ProcessTimesPass test class), wire it into NAMES and cmd_measure as a report with text and --json output and no --max/--min
4. [ ] Run the new classes and the whole test_measure module, then the real-ledger command, record median numbers as the before baseline in the task evidence
5. [ ] Capture one follow-up task per unmeasured process (discovered source) so each gets its own timing event and its own agent pass
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_measure -k ProcessTimes` → ✗ exit 1 · run.py: no test matches test_measure with -k ProcessTimes [ran] [world c30dcdb9a4] (2026-12-03T19:01:58Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k ProcessTimesArgs` → ✗ exit 1 · run.py: no test matches test_measure with -k ProcessTimesArgs [ran] [world c30dcdb9a4] (2026-12-03T19:01:58Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k ProcessTimesPass` → ✗ exit 1 · run.py: no test matches test_measure with -k ProcessTimesPass [ran] [world c30dcdb9a4] (2026-12-03T19:01:58Z)
- (ac 4) `sampo measure process-times --window 30 --json` → ✗ exit 1 · sampo: measure: unknown name 'process-times'; registered: accept-to-live, accept-to-pushed, cpu-per-lane, pipeline-in-use, review-cost, scorecard-past-bar / e.g.: sampo measure [ran] [world c30dcdb9a4] (2026-12-03T19:01:58Z)
## Log
- 2026-11-06T17:00:43Z created
## Follow-ups captured
