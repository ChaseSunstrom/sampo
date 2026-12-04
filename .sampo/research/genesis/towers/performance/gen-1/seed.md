# Seed — generation 1 (tower performance)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (performance is this
tower's focus, so its generations work the performance gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; research/direction.md §3 ("Fast"), §4.2, §4.3, §4.5, §7 and
§8's measures; the code under plugin/lib/sampo (cpu.py, selfgate.py, doctor.py, train.py, louhi.py, rune.py) and
plugin/tests (run.py, forkcli.py, bench_hooks.py, test_cli_speed.py); the project ledger's check_run rows
(2026-11-01 to 2026-11-08); state/events.jsonl tool and hook_ms lines (2026-11-03 to 2026-11-08); state/cpu.json; a
20 s `sampo cpu` sample of the main session's scope; the root exam.jsonl and coverage.md; T-3757's brief; the gen-1
seeds of the sibling towers efficiency, aspect-12-staying-lean-a, aspect-9-orchestration, aspect-6-verifying-anyth and
aspect-1-initiative. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

Fast is the first pillar of direction.md after quality, and CPU is the measure it is furthest from: §8 reads agent CPU
at 55% of the machine against a goal of 10% at ~100 agents (§4.2), with 75 finished lanes waiting to merge. The
user's words: "how come the train tests take so long" and "Why is the push taking so long" (11-06); "my CPU is being
constantly eaten, so it has to be something else" and "I thought performance issues were fixed like 600 tasks ago"
(11-07). §7 resolves the tensions: nothing lands unproven, so proof is made fast; agents fan out wide, so each one's
footprint is cut. This tower's unit is therefore **wall time and CPU per verified result**: minutes from a finished
lane to landed and shipped, CPU-seconds per proven fix, and the machine's share at N agents, with nothing proven less.

Sampo already has parts for it:
- Measuring CPU: sampo cpu (cpu.py: a scope's cgroup v2 cpu.stat, split by kind through OWNERS, the 10% goal,
  selfcheck.cpu_goal's average over 10+ minutes in state/cpu.json); doctor's PSI cpu-pressure reader.
- Holding wins, in flight: T-3757 (active, its four steps done, not merged yet; reused, never rebuilt): run.py measures each class's CPU and the run's total, forked fm
  calls count toward their class, and the train's gate runs leave out a lane that raises a class over 2x and +20 s
  of its baseline; sampo cpu shows the suite's CPU per day. selfgate._paired (T-3176) benches base and branch hooks
  in pairs within a LOAD_BAND, so a hook can't land slower; bench_hooks.py and the doctor's SLO row judge hook p95.
- Fast tests: run.py runs classes in parallel under cpu_slot and suite_slot (T-3614: builders never starve the
  train's slots), keeps per-unit times (times_path) and a run cache; forkcli.py (T-3252, T-3572, T-3678) answers the
  tests' fm calls from one forked interpreter; fm check --affected and the ambient runner (owned by efficiency).
- Finding slow code: louhi's "slow" kind; fm graph pack ranks a task's read-set.

What is missing, from records Sampo didn't author first:
1. **The exam measures a pattern, not performance.** louhi's slow kind is one template in all six languages: a
   quadratic dedupe (louhi.py:132, :196). On it the finders arm scores 80/80 over 3 lines, a lexical match; the
   local smith arm 69/296; there is no foreman or plain line. Nothing plants a slow path that only a measured run
   reveals, nothing grades a fix by a measured speedup on a hidden workload, and nothing plants a regression beside
   noise-only changes (standing intent 6: a check that measures format instead of substance is a bug). The root
   coverage.md's Performance heading holds 2 cells; this tower has none (fm genesis status: 0 of 0 cells, 1 problem).
2. **The test suite is the CPU and the pipes' floor.** check_run rows: the full suite (python3 plugin/tests/run.py)
   ran 308 times in the week, p50 297 s, p95 771 s, 32.0 h in all, and every train, finish and ship waits on it. A
   20 s sample of the main session's scope (2026-11-08): 12.5 cores, 12.1 of them tests. run.py's largest times file
   holds 4,208 units summing to 154 min, with a flat tail (the top 15 are 13%; the 33 over 30 s are 20%), so the cost
   is per-test overhead, not a few slow tests: 208 of 422 test files call subprocess directly, 218 git init calls,
   150 time.sleep calls, and the fork server answers fm calls only. T-3757 stops the suite getting dearer; nothing
   makes it cheaper.
3. **The machine has no CPU ledger.** state/cpu.json: the main session's scope averaged 8.41 cores over 20 minutes
   (2026-11-08 06:19), more than half the machine by itself. cpu.py reads one scope at a time (FOREMAN_CGROUP is for
   tests); nothing attributes CPU across every session, lane, builder, fm serve and fm ui process to a kind and a task,
   no per-agent footprint is a number with a trend, and T-3757 gates the suite but not the always-on processes (hooks,
   statusline, fm ui, fm serve) or builders' runs (its non-goals). So the drain the user named has no measured cause.
4. **The pipes have no clock.** The ledger's week holds 375 lane_merge and 35 lane_train_red events and no train or
   ship stage timing (queue wait, slot wait, rebase, probe, full gates, bisect, push): direction §8 reads 75 finished
   lanes waiting and 40 landed commits not shipped (oldest 9 h), and the "a wait is a check" lesson records a ship
   starved 4 h waiting for idle, yet a slow land has no top stage to cut.
5. **Sampo's own verbs have slow tails and no budget.** events.jsonl, single-verb Bash calls: task set 465 calls, p50
   1.6 s, p95 16.5 s; task log 130, p50 0.7 s, p95 125 s; task ac p95 14.7 s; task new p95 8.9 s; capture p95 7.3 s;
   focus p50 5.0 s. Importing sampo.cli takes 35 ms (python -X importtime), so the tail is in each verb's work or
   waits, and nothing records which (a lock wait, an index rebuild, git, a hook, a model call). Hooks have a latency
   budget and a gate; verbs have neither.
6. **Speed claims are typed.** sampo prove --rollup: 95 perf-typed rows and 1 perf-noise row. selfgate._paired is
   the only paired, load-aware comparison and it serves hooks alone; no task, critique, trial or project can call a
   comparator that returns faster, slower or no difference with an interval.
7. **No project gets a performance row.** rune.py's spec writes no performance row for a project, its finders match
   a template instead of reading a profile, and nothing runs a project's own tests or benchmarks under a profiler.

Every Mission is judged by one question: after it, does Sampo, on any task in any project, reach the same verified
result sooner and on less CPU (minutes to land, CPU-seconds per verified result, the machine's share at N agents),
with the same tests and assertions still passing and a held-out score that says so (the held-out third of
Mission 1's perf kinds, which no Mission sees, each fix's speedup judged by Mission 2's comparator)? A Mission that only adds a
report, a gauge or a verb no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): efficiency's Missions own work that needn't happen (proof run
twice, cached greens, derivations redone, steps that decide nothing); aspect-12's own the hook SLO and native fast
path (PreToolUse p50 76 ms, p95 470 ms over 71,567 calls in the window), each reply's context and the lean ratchet on
a lane's overhead; aspect-9's own the dispatcher's slot and CPU policy and the causes of train reds; aspect-6's own
running proofs by default and the per-claim ledger (its Mission 4 names the typed perf proofs); aspect-1's own
finding defects in any repo in general. This tower owns each run costing less wall time and CPU: the suite itself,
the machine's CPU ledger and per-agent footprint, the pipes' clock and their top stage, the verbs' tails, the perf
comparator every one of those calls, and the performance row for any project. Whichever tower lands a shared part
first builds it; the other reuses it and says so in its critique.

Not built here (tier 1, to the inbox, nothing dropped silently): selfgate logs self_gate_timing_skipped (105 in the
week) with only the sha and files, never which needs_timing rule said no, so a skipped timing can't be audited.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it, then the
comparator every speed claim is proven with; ≤ 8 Missions, one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-perf-exam.md | #6, #1, #12 | performance graded by measurement: child-authored kinds whose slow path only a measured run reveals (an N+1 query, a quadratic that shows only at scale, I/O inside a loop, a cache its own key defeats, a regex or connection built per call, blocking I/O on an async path), graded on a measured speedup over a hidden workload with hidden behaviour tests still green, in all 6 louhi.LANGS (3); a perf-regress kind: commits that slow a path by a planted factor beside noise-only commits, graded on the slow ones caught and no false alarm (3); a Sampo self-performance scorecard read from records Sampo didn't write for it (check_run seconds, cgroup cpu.stat, events.jsonl tool and hook ms), trended per day (2) | — |
| 2 | mission-perf-proof.md | #6, #8, #10 | one perf comparator: base and branch run paired and interleaved on the same machine, CPU time beside wall, repeated until an interval decides or a cap stops it, load recorded (selfgate._paired made general) (3); every faster or slower claim in a task, critique, commit or trial a measured verdict with its interval, and the 95 perf-typed rows proved or labelled unproven (3); a project's own benchmark harness used when it has one (3) | 1 |
| 3 | mission-perf-suite.md | #12, #6, #9 | the suite profiled by cause (interpreter start, imports, subprocess and fork-server calls, git, file system, sleeps and polls, the tests' own work) from CPU accounting and sampling, not guesses (3); the top causes cut where every test routes through: template repos copied instead of git init, Sampo's subprocesses through the fork server, waits on events instead of sleeps, read-only fixtures shared per run (3); full-suite wall p50 and CPU-seconds per run each at most half of this Seed's baseline (297 s), at the same tests and assertions (3) | 1, 2 |
| 4 | mission-perf-machine.md | #12, #9, #11 | a machine-wide CPU ledger: every Sampo scope's and lane's cpu.stat, sampled by the existing self-check and attributed by kind, session and task (3); the per-agent footprint at idle and at work as one number with a trend toward direction §4.2's 10% at ~100 agents (3); the top consumer cut each generation, the drain the user named traced to a measured cause (3); T-3757's hold extended to the always-on processes' CPU per idle hour (3) | 1, 2 |
| 5 | mission-perf-verbs.md | #12, #4 | spans on every verb call (lock wait, index, git, subprocess, hook, model) at a cost under a millisecond (2); the tail's cause cut where every write routes through (3); a latency budget per verb class, checked by fm doctor and held at the train as the hook SLO is (3); read verbs answered by a warm per-project process where it verifies (4) | 1, 2 |
| 6 | mission-perf-pipes.md | #9, #4, #12 | a stage clock on every train and ship (queue wait, slot wait, rebase, probe, full gates, bisect, push) as ledger events (2); minutes from lane finished to landed and from landed to shipped, p50 and p95 per day, on fm next and the status line (2); the top stage cut: the next batch's gates started on the speculated head while the current batch pushes, bisection reusing per-class results, every wait-for-idle given a deadline (3); finished lanes waiting kept under the lane cap (3) | 1, 3 |
| 7 | mission-perf-genesis.md | #13, #1, #10 | fm genesis spec writes a performance row for any project fitted to its kind (a service's p95 latency and throughput, a CLI's start under load, a library's benchmarks, a data job's rows per second, a UI's frame time) with its exam kinds (3–4); finders read runtime signals: the project's own tests and benchmarks run under the profiler its stack card names, hotspots ranked by samples, each slow path proven on a scaled input and fixed in a lane with Mission 2's verdict (3–4); a perf regression gate built for the project's own CI as a candidate in a lane (3) | 1, 2 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 24 tiered gaps, 20 are tier 3–4 (Mission 1's scorecard, Mission 5's spans and Mission 6's clock
and land times are tier 2), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **perf-exam.** louhi.py (KINDS, LANGS, the slow template), the exam runner's grading against the key and the
   finders arm. Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per area named in
   "What is missing") and coverage.md (the performance row at moonscale's five scales and gen-0's stages × surfaces,
   each cell F, I or N/A, grounded in a file that exists today). Each scenario's hidden key names the slow path, the
   workload that exposes it, the minimum speedup and the behaviour tests; a fix that changes behaviour or never runs
   the workload scores zero, and a lexical find with no measured run counts as found, never as proved. Session path:
   fm exam scorecard, which the next Seed, fm next and direction.md §8's Efficient row read.
2. **perf-proof.** selfgate._paired, LOAD_BAND and its bench cache, bench_hooks.run_bench, prove's perf-typed and
   perf-noise kinds, the trials registry (gen-0 §6: every self-change a trial with its metric). The verdict is
   faster, slower or no difference, with the interval, the run count and the load per CPU; a claim without one stays
   labelled unproven, never passed. aspect-6's Mission 4 runs proofs by default; this one builds what it calls.
   Session path: sampo task evidence and sampo prove for speed claims, and Missions 3 to 7's own evidence.
3. **perf-suite.** plugin/tests/run.py (plan, classes, cpu_slot, suite_slot, times_path, the run cache), forkcli.py,
   helpers.py and T-3757's per-class CPU (reused once it lands, not rebuilt). First the profile of one full run in a
   throwaway tree, by cause; then each cut in the shared helper every caller routes through. Never fewer tests,
   weaker assertions or a new skip: the class, test and assertion counts before and after are part of the evidence,
   and a cut that makes a test flaky is reverted. Session path: every fm check, fm task finish, train and ship, so
   every session gets it without being told.
4. **perf-machine.** cpu.py (scope, sample, kind, OWNERS, remember, goal_line), selfcheck.cpu_goal, state/cpu.json and
   doctor's PSI reader; cgroup and /proc only, no new daemon unless it pays for itself on the same meter. The
   footprint is CPU-seconds per agent-hour at idle and at work, by kind, with the machine's share at today's agent
   count. The drain gets an answer of the form "X uses Y cores because Z", measured, and its cut is read by the same
   meter afterwards. sampo cpu cap stays the user's (cpu.py: Sampo never sets it): a throttle is never the cut.
   Session path: the self-check line at session start and fm next, sampo cpu, and the Board's CPU panel.
5. **perf-verbs.** core.lock and its holders (lock-holds.log), the writers of briefs-index.json and briefs-open.json,
   the hooks a verb triggers, cli.py's dispatch; events.jsonl's tool ms as the outside record. Spans are a few
   monotonic stamps added to the event line a call already writes, never a new file per call. The warm process is
   tier 4, so fm lane new ID --spike first. Session path: every Sampo verb, the doctor's SLO rows and the train.
6. **perf-pipes.** train.py (the probe jobs, _ran_green, bisection), the ship verb and its waits, fm lane train, the
   ledger's lane_merge and lane_train_red events. The clock first, one ledger event per stage with its seconds, then
   the top stage cut with evidence. The full gates before a push still run; a speculated batch whose base push fails
   is discarded and rerun. Session path: fm lane train, fm ship, fm next (a stalled pipe is the next action) and the
   status line.
7. **perf-genesis.** rune.py (spec, draft, _caps, _kinds, FALLBACK) and spec.md, the stack cards (fm lib), and
   fm plugins find for a missing profiler (queued through #5, never self-installed). Its exam: held-out generated
   projects with planted slow paths and a planted regression, which the tower fm genesis runs there has to close
   with Mission 2's verdicts. aspect-12's lean-and-safe row keeps bundle size, cold start, dependency count and CI
   minutes, and efficiency's keeps CI reruns and LLM calls; this row is runtime speed and scaling. A CI gate that
   would leave the machine (a push, a workflow change on a remote) is an outward action queued for the user's grant.
   Session path: fm genesis draft from a one-line or empty request, and fm find --rank in an unfamiliar repo.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: neurobiology, myelination. A nerve fibre that fires often gets wrapped in myelin and carries its
  signal up to a hundred times faster; the body spends insulation only where the traffic is, and strips it where use
  stops. Borrow that mechanism and say what it becomes for performance. One candidate to weigh, not a pick: Sampo
  samples where its own CPU goes on real sessions, and the hot paths get "myelinated" in throwaway lanes (memoized
  on content hashes, moved into a warm process, compiled, or rewritten by a genetic-improvement loop), each variant
  kept only when the full suite passes and Mission 2's comparator says faster, and unwrapped when the traffic moves.
  The 2030 version, worked back to a slice buildable today, goes further: a harness whose every hot path is
  continuously re-specialised for this machine's workload, every speedup proven and reversible.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2 and direction.md §3 and §4; the gap-map rows and coverage cells it
  closes; the exam kinds it adds (child-authored scenarios, --author child, that never see Sampo's code or the
  Missions; template scenarios, --author self, are a free fixture only; ≥ 9 per kind, so the held-out third is ≥ 3);
  3+ approaches, "use what exists" and "do less" among them, with the choice and why; tier 3–4 at least 70% of what
  it builds, each tier backed by the gap it closes; an fm intake block with one '## Grounding' bullet per brief; its
  session path; done-when, stated as wall time and CPU per verified result on held-out scenarios with nothing
  proven less.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses
  fitted to performance (the user watching the CPU eaten while ~100 agents run; the merge train with 75 lanes
  waiting; the profiler's flame graph as the only witness; the statistician who trusts no single run; the pager for
  a p95 regression) plus inversion (how performance fails or gets gamed: a faster run that tests less, a number
  taken on an idle machine, CPU moved to another scope or a later run, a throttle passed off as a cut, a benchmark
  tuned to itself), sci-fi (the 2030 version worked back to a slice buildable today), self-modification and ≥ 2
  lenses of its own, defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two
  credible designs → fm lane race; red-first tests; fm task finish with its audits.
- **Honest speed**: a gain counts only when the same tests and assertions run and pass, it is measured paired
  against the base on the same machine with the load recorded, and the cost was cut, not moved (to another scope, a
  background job, a later rerun or the user's wait). Every gain is a registered trial with the metric it should move
  (gen-0 §6), read from records Sampo didn't write for the trial: cgroup cpu.stat, check_run seconds, events.jsonl
  tool ms.
- **A shared machine**: 16 cores, shared with up to ~100 agents (the user's profile). A Mission's own benchmark and
  profile runs are niced, never set FOREMAN_LOAD_GATE=0, never starve the train's test slots (T-3614), and a
  measurement taken under load says so (CPU time beside wall).
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at the several timing records (cpu.py's samples, run.py's
  times file, bench_hooks, selfgate's bench cache, the doctor's SLO rows), which one record could feed; each goes
  only with evidence. Hook p95, rules size and injected context may not grow.
- **Outside material**: one fm research ask per stuck gap and the indexed sources (fm lib search), the targeted form
  gen-0 §5 allows.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

Mission 1 first: gap-map.md and coverage.md, then the perf kinds and the scorecard every other Mission is graded on.
Then Mission 2, the comparator every gain is proven with. Then 3, 4, 5 and 7 in parallel lanes up to fm lane max, and
6 once 3 is merged (the suite's speed moves the pipes' top stage, so the clock is read after it); the moonshot
alongside (the user's steer of 2026-10-31: independent Missions run in parallel lanes, merged in table order). After
each Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs planned, wall time and CPU per verified
result before and after on the held-out split, outside signals (fm outcomes, fm second, foreman vs plain on
held-out), coverage cells filled, not-yet items added or retried, what failed, what the next Seed should change).
After all: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's
Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree, fm ask ID core
  queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens. This tower makes proof fast, never
  smaller: a gain that drops a test, an assertion, a gate or a guard check is reverted.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191):

A harness that figures out and does everything itself. The user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. Every steer is a miss to learn from.

1. Anticipate: generalize the pattern behind each steer; before filing a tower doc, ask what the user would say if they read it now, and act on that first; more ambitious, complete, general and honest, with less hand-holding.
2. Act, don't advise: a capability counts only when real sessions use it by default; one a session doesn't call is a top gap.
3. Next-level, not polish: tier 3-4 first, one moonshot a generation, nothing killed for ambition; a failure goes to not-yet and is retried.
4. Complete, and the frame grows: a capability is done with its tests, exam, docs and every surface; new capabilities, rows, lenses and exam kinds are added with evidence.
5. General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules.
6. Truth over self-image: signals Sampo didn't author; a check that measures format instead of substance is a bug.
7. Spend where it decides something.
8. Every lesson becomes code: a rule plus an automatic check, in the same task.
9. Never trade safety for autonomy.
