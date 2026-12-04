---
id: T-4312
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4309, T-5105, T-5106, T-5107, T-5108, T-5109, T-5110, T-5111, T-5112, T-5113, T-5114, T-5115, T-5116, T-5117, T-5118, T-5119]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
big_branch: big/T-4312
big_cut: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
batched_in: T-6729
---
# Ten percent CPU at a hundred agents
## Raw request
> Milestone m5 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Ten percent CPU at a hundred agents. Outcome: per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
## Interpretation
per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4312.
## Assumptions (confidence)
## Acceptance criteria
- [ ] per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
- [ ] the 10% goal at 100 agents is data: each surface (hooks, verbs, tests, merge queue, ui) has a share, and each line a CPU allowance per call derived from it
- [ ] hook calls, CLI verbs and test runs record their own CPU, and test runs the processes they start, so every number the forecast uses is measured
- [ ] sampo cpu forecast gives each line's calls per agent-hour, CPU per call and share of the machine at N agents, exits 1 over --max, and sampo measure cpu-at-100 reads it
- [ ] per-verb and per-hook CPU budgets are gated at merge: each hot verb holds a speed promise and each high-rate hook event a CPU ceiling in the suite the train runs
- [ ] the hook path is cut: PostToolUse for read-only tools runs without the hook library, and read-only verbs and the context hooks reuse git answers
- [ ] the test runner's process fan-out is counted per class and held to its baseline at merge
- [ ] each hot path over its allowance carries a Rust decision (keep, port or rejected) with its python and native numbers
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4312, then sampo big check T-4312  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-18T21:00:35Z slice: T-5028 per-verb CPU promises for hot read verbs
- 2026-11-18T21:00:40Z slice: T-5030 Rust decisions recorded with numbers
- 2026-11-19T05:04:57Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:10:37Z big expand: budget=T-5105, proccpu=T-5106, spawns=T-5107, verbcpu=T-5108, uirows=T-5109, verbgate=T-5110, postlean=T-5111, fanoutgate=T-5112, forecast=T-5113, hookgate=T-5114, forecastcli=T-5115, measure=T-5116, rustrows=T-5117, gitkept=T-5118, gitkepthooks=T-5119
- 2026-11-19T06:22:22Z expanded by the milestone planner workflow: budget=T-5105 proccpu=T-5106 spawns=T-5107 verbcpu=T-5108 uirows=T-5109 verbgate=T-5110 postlean=T-5111 fanoutgate=T-5112 forecast=T-5113 hookgate=T-5114 forecastcli=T-5115 measure=T-5116 rustrows=T-5117 gitkept=T-5118 gitkepthooks=T-5119; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
decision: m5 of T-4232. Done means the 10% goal at 100 agents (cpu.GOAL, T-3592) is data split into per-surface allowances, every hook call, verb, status line call and test run records its own CPU, sampo cpu forecast turns those rows into the share at N agents, the hot verbs and hook events are gated at merge, the hook path and the tests' process fan-out are cut, and each hot path over its allowance has a Rust decision with its numbers
decision: 10% is the target of every efficiency change, never a cap or a throttle (T-3594); a gate holds today's measured level as a ratchet (a ratio to bare python or the class baseline); only the Integration's forecast holds the goal itself
decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
decision: relied on, in a lane: T-5028 hot read verbs (status, task list, queue) in PROMISES; T-5030 plugin/native/DECISIONS.json and test_native_decisions, the Rust decision ledger; T-4137 the live hook bench's runner flake (a runner factor); T-5000 hook caches skip fsync (write_atomic durable=False); T-4988 agents' scopes yield the CPU (cpu.idle, sampo cpu idle); T-5005 plugin/lib/sampo/measure.py and its MEASURES registry
decision: relied on, queued: T-3915 the native PreToolUse Bash fast-allow (adopt it); rustrows records its decision and number, the port stays T-3915's
decision: not planned again: a zygote for test classes (T-3663 measured interpreter start at 4.5% of a run's CPU and dropped it); the CPU is in test bodies and the processes they start
note: duplicates checked in review: no open task records hook, verb or status line CPU, counts a test run's processes (T-3667 measured them once with a scratch script; plugin/tests/run.py holds no counter), forecasts the share at N agents or lets PostToolUse skip the hook library; T-5028 and T-5030 are this milestone's own slices; T-3590 and T-3257 (captured) ask for a load bench and a hard cap, neither of which this plan builds
interface: plugin/data/cpu_budget.json {goal_pct, agents, cores_basis, shares {hooks, verbs, tests, merge, ui} summing to 100, rates {line: {surface, per_agent_hour}}, estimates {line: CPU ms per call}, hot_verbs [argv words]}; sampo.cpubudget.load() validates it and allowance(line) is the CPU ms per call the goal leaves a line: its surface's share of goal_pct of cores_basis at agents, over the summed calls per agent-hour of that surface's lines, so a surface's lines together hold its share, never each of them the whole of it
interface: estimates hold the per-call CPU of calls no process measures itself: sampo-fast's native PreToolUse answers (their hook_ms rows carry fast and no cpu, plugin/native/crates/sampo-fast/src/main.rs) and the hooks/fast launcher's own checks; seeded from the hook bench and T-3571's numbers, and the forecast marks each line that uses one as an estimate
interface: sampo.proccpu.own_cpu_ms() is the process's user plus system CPU in ms and kids_cpu_ms() its waited children's (os.times), the one reader every CPU row uses; proccpu.append(row) writes state/cpu.jsonl, which its writer rotates to cpu.jsonl.1 past 4 MB as hooks.log is rotated (T-3423); readers read both
interface: hook_ms rows in events.jsonl gain cpu (ms); the async events (PostToolUse, PostToolUseFailure, SubagentStart, SubagentStop) write kind hook_cpu {event, tool, cpu}, each command-line verb kind verb_cpu {verb, id, under, cpu, kids, ms} and the status lines kind line_cpu {line, cpu, n} to cpu.jsonl, never to events.jsonl: the drive's running-jobs read is the last 6000 events rows (hooks._running, T-2873), and a row per tool call and per verb call there would shorten the time it covers; readers of hook_ms (doctor SLO, friction, watch, live) see no new rows
interface: cli.main, on a command-line call only (argv None: never the hooks' in-process calls nor bare sampo's inner ones), sets SAMPO_VERB_ID to a fresh id for its children; a verb or test run started under one records it (under on verb_cpu, verb on the costs.jsonl row), and the forecast takes that CPU out of the starting verb's kids, so a sampo check's test run counts once, to tests
interface: the status lines (plugin/hooks/statusline, plugin/hooks/subagent-statusline) sample one call in ten into cpu.jsonl with n 10, so the rows stay a tenth of the calls
interface: run.py's run record gains cpu_s and spawns {kind: n} (git, python, fm, hook, bwrap, other), counted by an audit hook (subprocess.Popen; os.posix_spawn, os.fork, os.exec and os.system outside a Popen) in each class process and in forkcli's workers; a Popen that spawns through posix_spawn raises both events and counts once; each run appends {t, cpu_s, spawns, classes, kind, verb} to state/costs.jsonl beside its records, kept 14 days
interface: sampo cpu forecast [--agents N] [--max PCT] [--hours H] [--json]: per surface and line, calls per agent-hour times CPU per call gives cores and % of the machine at N agents beside the line's allowance, ranked; agent-hours come from subagent_start and subagent_stop rows plus sessions with tool rows; a window longer than the rows cover is clipped to them and says so; exit 1 over --max; sampo cpu's --window stays the show sample's seconds; sampo.cpuforecast.forecast(rows, budget, agents) is what sampo measure cpu-at-100 reads
interface: sampo measure (T-5005) reads minutes from the ledger; measure gives each MEASURES row its reader and unit, T-5005's two keep the ledger reader and minutes, and cpu-at-100 reads cpuforecast over the window's rows in percent
interface: the hook bench times PreToolUse through plugin/hooks/fast, the real entry, and PostToolUse for Read and Bash, so the launcher's own checks count
decision: Rust only per path with its number: every forecast line over its allowance has a DECISIONS.json row in T-5030's shape (keep, port or rejected; python ms, native ms; an estimate marked as one)
decision: the lean PostToolUse path lives outside the part of plugin/hooks/hook the native mirror hashes (ARGV to STDIN), reads stdin before the sampo.hooks import and hands it on through STDIN, writes the seen mark as T-5000 does (no fsync), and defers to sampo.hooks whenever a call needs more than the tool row and the seen mark
decision: speed_promises.py is verbgate's alone: hookgate's live ceiling is a Live class in test_hook_cpu_budgets, in the suite the train runs, that reuses speed_promises' two windows and T-4137's runner factor by import
decision: the gates' own cost counts: every Live row verbgate and hookgate add costs each train run its runs times its CPU; both print the CPU seconds their rows add to a run
decision: the fan-out cut past the ratchet waits on spawns' first numbers: the git reuse (gitkept, gitkepthooks) is the cut planned now; a class the forecast ranks over the tests' allowance becomes its own task then, and the Integration's measured forecast holds the goal until it is met
decision: tests use temp state dirs and fixture rows; no test runs a full suite, a model or a real 100-agent load
decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
note: external deps for the expand stage (depends_on): verbgate T-5028; postlean T-5000; forecastcli T-4988; hookgate T-4137; measure T-5005; rustrows T-5030; T-3915 stays queued and is only recorded
## Breakdown
[budget] The 10% goal as data: per-surface shares and per-call allowances
type: FEATURE
tier: S
files: plugin/data/cpu_budget.json, plugin/lib/sampo/cpubudget.py, plugin/tests/test_cpu_budget.py
covers: 2
criterion: shares sum to 100, a line's allowance is its surface's share of the goal's cores at the budget's agents over the summed calls per agent-hour of that surface's lines (two lines of one surface together hold its share), estimates are CPU ms per call, hot_verbs is a list of argv words, and a malformed file is refused naming the key :: python3 plugin/tests/run.py test_cpu_budget
step: write test_cpu_budget, then cpu_budget.json seeded from the measured per-call rates (PreToolUse, PostToolUse, the status lines, the hot verbs from tool rows) and the native and launcher estimates, then cpubudget.load and allowance

[proccpu] Hook calls record their own CPU
type: FEATURE
tier: S
files: plugin/lib/sampo/proccpu.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_cpu_rows.py
covers: 3
criterion: a PreToolUse call's hook_ms row carries cpu, a PostToolUse call writes one hook_cpu row with event, tool and cpu to cpu.jsonl and no new row to events.jsonl, cpu.jsonl past its cap rotates to cpu.jsonl.1 and a reader reads both, and the doctor SLO and friction read the same rows as before :: python3 plugin/tests/run.py test_hook_cpu_rows
step: write test_hook_cpu_rows, then proccpu.own_cpu_ms, kids_cpu_ms, append and its rotation, then the cpu field and the hook_cpu rows in hooks.run

[spawns] Test runs count the processes they start
type: FEATURE
tier: M
files: plugin/tests/run.py, plugin/tests/forkcli.py, plugin/tests/test_run_spawns.py
covers: 3, 7
criterion: a class that runs three git calls and two fm calls reports spawns with git 3 and fm 2 in its run record and closing line, a Popen that spawns through posix_spawn counts once, git started inside a forked fm call counts to that class, and each run appends one costs.jsonl row with cpu_s, spawns and the SAMPO_VERB_ID it ran under :: python3 plugin/tests/run.py test_run_spawns
step: write test_run_spawns, then the audit-hook counter in the class boot and in forkcli workers, summed per class beside its CPU file
step: put cpu_s and spawns in the run record and closing line, and append the costs.jsonl row with its 14-day prune

[verbcpu] CLI verbs record their own CPU
type: FEATURE
tier: S
files: plugin/lib/sampo/verbcpu.py, plugin/lib/sampo/cli.py, plugin/tests/test_verb_cpu_rows.py
after: proccpu
covers: 3
criterion: a command-line verb call appends one verb_cpu row to cpu.jsonl with its verb words, id, cpu, kids and ms at exit, a refused verb too; an in-process main call (the hooks, bare sampo's inner calls) and complete write none; its children see SAMPO_VERB_ID, and a verb started under another names that id as under :: python3 plugin/tests/run.py test_verb_cpu_rows
step: write test_verb_cpu_rows, then verbcpu.start and record around the command-line call in cli.main, its finally writing the row

[uirows] The status lines record their CPU
type: FEATURE
tier: S
files: plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_status_cpu_rows.py
after: proccpu
covers: 3
criterion: one statusline call in ten and one subagent statusline call in ten append a line_cpu row with line, cpu and n 10 to cpu.jsonl, the other nine write nothing, and a failed write still prints the line :: python3 plugin/tests/run.py test_status_cpu_rows
step: write test_status_cpu_rows with the sample pinned by a test knob, then the sampled append through proccpu in both scripts

[verbgate] Every hot verb holds a speed promise
type: FEATURE
tier: S
files: plugin/tests/speed_promises.py, plugin/tests/test_verb_budgets.py
after: budget
covers: 5
criterion: PROMISES holds a row for every verb in cpu_budget.json hot_verbs (task set, lane list, task evidence, lease take, outline among them), and a hot verb with no row fails the test naming it :: python3 plugin/tests/run.py test_verb_budgets
step: write test_verb_budgets, then measured rows with headroom for the missing hot verbs in a scratch project, and the CPU seconds the new rows add to a Live run printed

[postlean] PostToolUse for read-only tools skips the hook library
type: PERFORMANCE
tier: M
files: plugin/hooks/hook, plugin/lib/sampo/posthot.py, plugin/tests/test_post_lean.py
after: proccpu
covers: 6
criterion: a PostToolUse Read, Grep or Glob call writes the same tool row and seen mark as the full path and its hook_cpu row to cpu.jsonl without importing sampo.hooks, and a call with an urge, a pause stamp, a risk folder or a pending prompt takes the full path :: python3 plugin/tests/run.py test_post_lean
step: write test_post_lean comparing rows from both paths, then posthot.run and the branch in hooks/hook after the mirrored part, stdin read once and handed on

[fanoutgate] The merge gate holds each class's process count to its baseline
type: FEATURE
tier: S
files: plugin/tests/run.py, plugin/tests/test_run_spawn_gate.py
after: spawns
covers: 7
criterion: the train's baseline keeps each class's spawns beside its CPU, a lane that raises a class over 2x and +20 processes is left out with the numbers, and a class under the margin passes :: python3 plugin/tests/run.py test_run_spawn_gate
step: write test_run_spawn_gate, then spawns in the T-3757 baseline record and its comparison

[forecast] The CPU forecast: each line's share of the machine at N agents
type: FEATURE
tier: M
files: plugin/lib/sampo/cpuforecast.py, plugin/tests/test_cpu_forecast.py
after: budget, verbcpu, spawns, uirows
covers: 4
criterion: from fixture hook_ms, subagent and tool rows in events.jsonl, hook_cpu, verb_cpu and line_cpu rows in cpu.jsonl and costs.jsonl rows, forecast gives each line's calls per agent-hour, CPU per call and % of the machine at 100 agents beside its allowance, ranked; a fast hook_ms row with no cpu takes the budget's estimate, marked; a test run under a verb's id counts once, to tests; a window longer than the rows is clipped and said :: python3 plugin/tests/run.py test_cpu_forecast
step: write test_cpu_forecast on a temp state dir, then cpuforecast.rows, agent_hours and forecast

[forecastcli] sampo cpu forecast
type: FEATURE
tier: S
files: plugin/lib/sampo/cpu.py, plugin/lib/sampo/cli.py, plugin/tests/test_cpu_forecast_cli.py
after: forecast, verbcpu
covers: 4
criterion: sampo cpu forecast with --agents, --max, --hours and --json prints the ranked lines and the total from fixture rows, exits 1 over --max and 0 under it, and sampo cpu show keeps --window as its sample seconds :: python3 plugin/tests/run.py test_cpu_forecast_cli
step: write test_cpu_forecast_cli on a temp state dir, then the forecast action in cmd_cpu and its flags in the cpu parser

[hookgate] Each high-rate hook event holds a CPU ceiling at merge
type: FEATURE
tier: M
files: plugin/tests/bench_hooks.py, plugin/tests/fixtures/hook_payloads.json, plugin/tests/test_hook_cpu_budgets.py
after: budget, postlean
covers: 5
criterion: the bench times PreToolUse Bash through hooks/fast and PostToolUse Read and Bash, each event's CPU p50 is held to its ratio to bare python with its allowance printed beside, and an over-ratio event fails in two windows naming it :: python3 plugin/tests/run.py test_hook_cpu_budgets
step: write test_hook_cpu_budgets with a fake timer, then the fixtures, the fast entry and the CPU ratios in bench_hooks
step: add the Live class that runs those events in the suite the train runs, reusing speed_promises' two windows and the runner factor by import, and printing the CPU seconds it adds

[gitkept] Read-only verbs reuse git answers
type: PERFORMANCE
tier: S
files: plugin/lib/sampo/gitkept.py, plugin/lib/sampo/cli.py, plugin/tests/test_git_kept.py
after: forecastcli
covers: 6
criterion: a read-only verb that asks a ref-only git question asked earlier in the call or by the last call, refs standing still, starts no git; a moved ref asks again; a verb that writes refs never reuses an answer :: python3 plugin/tests/run.py test_git_kept
step: write test_git_kept counting git processes, then gitkept.kept (the kept answers keyed on core.git_stamp, as watch._git_kept keeps them) and gitkept.READ_ONLY turned on around those verbs in cli.main

[gitkepthooks] The context hooks and fm ui share the kept git answers
type: PERFORMANCE
tier: S
files: plugin/lib/sampo/hooks.py, plugin/lib/sampo/watch.py, plugin/tests/test_git_kept_hooks.py
after: gitkept, proccpu
covers: 6
criterion: a SessionStart or UserPromptSubmit hook that asks a ref-only git question the last call asked, refs standing still, starts no git, a moved ref asks again, and fm ui keeps its answers through gitkept.kept in the same cache file :: python3 plugin/tests/run.py test_git_kept_hooks
step: write test_git_kept_hooks counting git processes, then gitkept.kept around session_start and the prompt hook, and watch._git_kept as a call to it

[measure] sampo measure cpu-at-100
type: FEATURE
tier: S
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_cpu.py
after: forecast
covers: 4
criterion: sampo measure cpu-at-100 prints the forecast's % of the machine at 100 agents over the window and exits 1 above --max or with no rows, and T-5005's two measures keep their ledger reader, minutes and verdicts :: python3 plugin/tests/run.py test_measure_cpu test_measure
step: write test_measure_cpu with fixture rows, then a reader and a unit on each MEASURES row and the cpu-at-100 row reading cpuforecast.forecast

[rustrows] Each hot path over its allowance has a Rust decision with its numbers
type: FEATURE
tier: S
files: plugin/native/DECISIONS.json, plugin/tests/test_rust_candidates.py
after: forecast, postlean, hookgate
covers: 8
criterion: every forecast line over its allowance in the fixture has a DECISIONS.json row, and rows for PostToolUse Read, Grep and Glob, PreToolUse Bash (T-3915) and the fast launcher's checks carry python and native ms, an estimate marked :: python3 plugin/tests/run.py test_rust_candidates
step: write test_rust_candidates, then the rows from the forecast's ranking and the hook bench's numbers
## Integration
criterion: the CPU goal's parts work together, from the recorded rows to the forecast, the merge gates and the Rust decisions :: python3 plugin/tests/run.py test_cpu_budget test_hook_cpu_rows test_verb_cpu_rows test_status_cpu_rows test_run_spawns test_run_spawn_gate test_cpu_forecast test_cpu_forecast_cli test_measure_cpu test_measure test_verb_budgets test_hook_cpu_budgets test_post_lean test_git_kept test_git_kept_hooks test_rust_candidates test_speed_promises test_native_decisions test_cpu
covers: 1
criterion: the measured forecast keeps 100 agents within the 10% goal over a day of real rows :: sampo measure cpu-at-100 --max 10 --window 1
covers: 1
## Children
budget → T-5105  The 10% goal as data: per-surface shares and per-call allow…  (block 71517edf)
proccpu → T-5106  Hook calls record their own CPU  (block 046f72d8)
spawns → T-5107  Test runs count the processes they start  (block 2cda9c6b)
verbcpu → T-5108  CLI verbs record their own CPU  (block 68e62252)
uirows → T-5109  The status lines record their CPU  (block ece7f573)
verbgate → T-5110  Every hot verb holds a speed promise  (block 658e6cf2)
postlean → T-5111  PostToolUse for read-only tools skips the hook library  (block 1c2c68e8)
fanoutgate → T-5112  The merge gate holds each class's process count to its base…  (block 984f9b4b)
forecast → T-5113  The CPU forecast: each line's share of the machine at N age…  (block 9a5fe845)
hookgate → T-5114  Each high-rate hook event holds a CPU ceiling at merge  (block 8f235fca)
forecastcli → T-5115  sampo cpu forecast  (block 1c5e1fc7)
measure → T-5116  sampo measure cpu-at-100  (block f1bddf1e)
rustrows → T-5117  Each hot path over its allowance has a Rust decision with i…  (block 22a08afe)
gitkept → T-5118  Read-only verbs reuse git answers  (block 71bfc437)
gitkepthooks → T-5119  The context hooks and fm ui share the kept git answers  (block 5759db30)
