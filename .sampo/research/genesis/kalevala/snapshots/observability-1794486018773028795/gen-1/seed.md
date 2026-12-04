# Seed — generation 1 (tower observability)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (observability is this
tower's focus, so its generations work the observability gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (its Observability row has 2 of
its cells filled) and gap-map.md; the code under plugin/lib/sampo (hooks.py's log_error and hook timing, core.py's
log_event and global_events, integrations.py's timeline and glance, instr.py, mcp.py's logs/trace/fail/why tools,
doctor.py's check_hook_slo, friction.py, watch.py, live.py, cost.py, cpu.py, incident.py, ambient.py, away.py);
plugin/observability (a Grafana and telegraf recipe for Claude Code's own telemetry); state/events.jsonl and its
rotations in state/logs, state/logs/hooks.log and state/logs/stacks, each project's ledger.jsonl; the Claude Code
transcripts under ~/.claude/projects; the gen-1 seeds of the sibling towers aspect-7-self-repair-and,
aspect-9-orchestration, aspect-10-beyond-code, aspect-12-staying-lean-a, efficiency and memory. This tower has no
gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Observability" here means whether Sampo can see what it and the software it works on actually did, at run time, and
act on what it sees without being told: where the time and the failures went in a task, a session, a lane or a hook;
which of its own features silently stopped working; when a wait, a rate or a latency has left its normal range; why
it did what it did; and, in any project, the runtime evidence (logs, traces, profiles, metrics) that static reading
can't give. A signal that is written and never read by a session path is a log, not observability. Sampo already has
parts:
- Three stores. state/events.jsonl, global (hook_ms, tool, bg_start/bg_done, subagent_start/stop, inject, guard_block,
  tool_fail, drive, lesson_shown; 185,736 events 2026-11-03 → 11-08, 37.7 MB, about 7.5 MB a day; fm tidy rotates it
  into state/logs and keeps 3, 12–34 MB each). Each project's ledger.jsonl, hash-chained (prev), every event with
  session_id and task (62,458 events of 147 kinds here since 2026-11-01). state/logs/hooks.log, plain text: every
  exception a fail-open handler swallows (hooks.py log_error, hooks.py:251).
- Readers. fm timeline exports one task's ledger as Perfetto/Chrome trace JSON or, with --otlp, OTLP JSON
  (integrations.py); fm glance prints the status as one JSON line; fm watch (curses, --once) and fm watch --web
  (live.py) show what Sampo is doing; fm cost reads tokens per session, task and tool from the transcripts; fm cpu
  measures this session's CPU from cgroup cpu.stat; fm doctor's hook SLO reads PreToolUse hook_ms at calm load
  (doctor.py:164); friction.py's digest quotes the latest swallowed hook errors (friction.py:236); fm away sums a gap.
- Instruments. instr.py's zero-token sym, fail, logs, data and trace answer a failure, a log or a stack trace in a few
  capped lines; mcp.py serves them with impact and why (the commits and tasks behind a FILE:LINE) to any MCP client.
- For other projects: fm capture --incident runs a harm signal and opens an urgent FIX only when it is red
  (incident.py); ambient.py runs affected tests out of the model's turns and reports only a flip; plugin/observability
  documents how a user could send Claude Code's own OpenTelemetry metrics to telegraf, InfluxDB and Grafana by hand.

What is missing, from signals Sampo didn't author first:
1. **Nothing joins the stores.** None of the 89,707 hook_ms rows carries a session, a task or what the hook ran on;
   none of the 2,652 inject rows carries a session; none of the 72,918 tool rows, 8,738 bg_done rows or 2,796
   subagent_stop rows names its task; bg_done carries no command and no duration, and 2,432 bg_start rows can't be
   paired with 8,738 bg_done rows. The ledger has session and task but no durations outside check_run's per-command
   seconds. hooks.log is free text with neither. "Where did this task's 4 hours go", "which hook made this turn slow",
   "what was this lane doing when it stopped" is a hand join across three files and the transcripts, every time.
2. **The readers that exist are not used.** Of 2,790 Claude Code transcripts in the last 30 days, 1,200 ran sampo or
   fm; fm timeline ran in 0, fm capture --incident in 0, fm glance, fm away, fm why and fm which --instruments in 1
   each, fm watch in 2, fm digest in 4, fm cost in 14, fm friction in 14. No transcript in those 30 days called the
   MCP server's logs, trace, fail, why or impact tool. Claude Code's own telemetry is off (no
   CLAUDE_CODE_ENABLE_TELEMETRY in the user's settings), so the plugin/observability dashboard has no data, and
   Sampo's own events never reach it.
3. **Features die silently.** Non-guard handlers fail open (hooks.py:3): an exception is a line in hooks.log and the
   hook exits 0. hooks.log holds NameErrors for _veto_note, _new_context_file, _mask_substs, _IFS_USE and _UPDATE
   (each a feature that ran as a no-op until someone noticed), 18 "Project takes 0 arguments", 10 "Ctx: unexpected
   argument 'cwd'", 8 ENOSPC (disk full; only doctor.py reads free space), 141 BlockingIOError lock waits; 139 errors on
   2026-11-06 and 32 on 11-07, and no trigger fired on any of them. A feature that stops producing output without an
   exception (a note that never injects, a tripwire that never matches) leaves no trace at all.
4. **No normal range, so no anomaly.** PreToolUse ran 71,553 times: p50 76 ms, p95 471 ms; at calm load (under 0.5
   per CPU) 6,329 runs, p95 179 ms against the 150 ms SLO; Stop p95 1,216 ms; SessionStart p95 1,822 ms. Only the hook
   SLO has a bar, and only fm doctor reads it. Nothing learns the typical duration of a gate, a ship, a lane train, a
   background job or a CI run, so a wait twice its usual length is noticed by the user ("a wait is a check": ship
   starved 4 h before anyone looked), never by Sampo.
5. **"Why did it do that" has no answer.** 655 guard blocks and 2,652 injected notes since 2026-11-03, and 300
   decision events since 11-01, carry what they did, not the rule, lesson, input or earlier event that caused them; fm why answers git and task
   history for a line of code, not for an action Sampo took.
6. **Runtime evidence in other projects is thin.** Initiative's finders read code; instr.py reads a log or a trace a
   person already has. Nothing runs a project under instrumentation in a throwaway copy (its tests and entry points
   with a profiler, tracemalloc, warnings as errors, the stack's own tracing) to find what only shows at run time: a
   swallowed exception, an N+1 query, a retry storm, a leak, a slow test, a hot path.
7. **No exam measures observability.** spec.md has no observability kind; nothing grades whether Sampo finds a
   runtime-only defect, notices a dead feature or a stuck wait, attributes a regression to its revision, or answers a
   "why" question about a run against a key. fm genesis status: exam, 0 results.
8. **No coverage.** The root coverage.md's Observability row fills 2 cells (understand × MCP, understand × CLI); this
   tower has no coverage.md (fm genesis status: coverage 0 of 0 cells, 1 problem).

Every Mission is judged by one question: after it, does a fresh Sampo session, in this project or one it has never
seen, find out by itself and within a bounded time what actually happened (where the time went, what failed, what
went quiet, what is out of its normal range, why an action was taken), act on it without the user pointing at it, and
show a held-out score that measures observability's own share of the result? A Mission that only adds a report, a
store, a dashboard or a field no session path reads is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-12's mission-lean-hooks owns making hooks fast and judging
the SLO; aspect-9's mission-orch-ledger owns the worker ledger (each worker's heartbeat, tokens and dollars) and
mission-orch-recover its recovery; efficiency's mission-eff-outcome owns booking tokens to outcomes; aspect-7's
mission-self-repair-loop owns turning swallowed errors and friction into fixes; aspect-10's mission-beyond-operate owns
the incident ritual and runbooks for any project; aspect-1's mission-initiative-project-signals owns CI flakes and
issue leads. This tower owns the signal itself: one correlated trace of Sampo's runs written at source, feature
liveness, learned normal ranges and the anomaly detector, action provenance, runtime instrumentation of any project,
and the observability exam; the sibling Missions read what it writes. Whichever lands first builds a shared part (a
span id on the worker ledger, a liveness signal a swallowed error also feeds); the other reuses it and says so in its
critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; the trace
second, because Missions 3, 4 and 5 read it; ≤ 8 Missions, one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-obs-exam.md | #6, #1, #7 | this tower's gap-map.md and coverage.md Observability row, every stage × surface cell grounded (2); observability exam kinds: runtime (a defect visible only when the code runs: a swallowed exception, an N+1 query, a leak, a retry storm), silent (a planted handler that fails open or stops producing output), regress (a latency or error-rate regression planted in a generated history, found with its revision), wait (a stuck job, noticed within 1.5× its typical time), why (a question about a recorded run, answered against a key), each with a no-observability arm (the same agent with traces, instruments and baselines withheld) so observability's share is measured (3) | — |
| 2 | mission-obs-trace.md | #9, #7, #12 | one correlated trace of Sampo's own runs written at source: every hook run, tool call, injected note, guard verdict, background job, subagent, lane step, check and commit carries session, task, step, a span id and its parent, start and duration, so a task, session or lane is one tree (4); one reader, fm timeline grown, answers where the time went (critical path, self time by span kind), what failed and what was waited on, for a task, a session or a lane, in capped lines for the model and as Perfetto/OTLP for people (3); the three stores' duplicate keys and unpaired rows folded into it, not added beside them (2) | 1 |
| 3 | mission-obs-liveness.md | #7, #6, #12 | every fail-open handler and every feature that should leave a signal (an injected note, a tripwire, a lesson, a veto, a drive offer) declares the signal it emits; a feature that errors or goes quiet past its learned rate is named within a day with the last good revision, proven by replaying a recorded input through the handler red, and filed red-first (4); a per-project liveness map of which features fire where (3) | 1, 2 |
| 4 | mission-obs-baselines.md | #3, #7, #11 | normal ranges learned from Sampo's own history per key (each check command, ship, the lane train, each background job kind, CI, hook latency per event at its load, error rate per handler, disk free, state growth), with change-point detection; a value outside its range raises one ledger event, one band line and an automatic diagnosis probe (the span tree, the revision where it moved, a stack sample from state/logs/stacks), and a lead with the measure (4); every wait a session announces carries elapsed against typical from these ranges, and a wait past 1.5× is diagnosed that turn (3) | 2 |
| 5 | mission-obs-why.md | #8, #2, #9 | every action Sampo takes (a guard block, an injected note, a step it skipped, a model or lane it chose, a decision, a task it captured) records its cause: the rule, lesson, decision, input or earlier span that produced it, with file:line (3); fm why and the MCP why tool answer "why did Sampo do X" and "why didn't it do Y" from the trace, and the band, the pane and the final report link to it (3) | 2 |
| 6 | mission-obs-runtime.md | #1, #6, #10 | any project run under instrumentation in a throwaway copy, through its tests and entry points, with what the machine and the stack already have (cProfile and tracemalloc, warnings as errors, node --cpu-prof, the stack's own tracing, strace where present; OpenTelemetry auto-instrumentation only where the project already depends on it, any install queued as a grant) (4); its signals turned into proven leads (swallowed exceptions, repeated queries and I/O, retries, leaks, slow tests, hot paths), each with a failing test or a measured repro, handed to Initiative's ranking (3); instr.py's readers made the default path a session takes for logs and traces (3) | 1 |
| 7 | mission-obs-genesis.md | #13, #10 | fm genesis spec and draft write an observability row for any project kind (what it must emit and watch: logs, metrics, traces, health checks, SLOs, alerts) with Mission 1's exam kinds (3); observability on every surface: the trace, anomalies and dead features on the pane, the status line and fm watch --web; trace, why and anomaly tools over MCP for other agents and Desktop; Sampo's spans exported as OTLP beside Claude Code's own telemetry when the user turns it on, with the plugin/observability recipe updated to show them; a site page (3) | 2, 4 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 16 tiered gaps, 14 are tier 3–4 (two tier 2: Mission 1's gap map and coverage, Mission 2's store
fold), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **obs-exam.** louhi.py (KINDS, the families that plant history inside a scenario), exam.jsonl and the scorecard;
   the generated-repo fixtures in at least 6 languages. Runtime scenarios plant defects that pass a static read and
   only show when run; silent scenarios ship a Sampo-like hook module with one handler that fails open; regress
   scenarios ship a generated git history whose timings move at one revision; why scenarios ship a recorded ledger and
   trace with a hidden answer key. Session path: the tower's own select and sweep read the scores.
2. **obs-trace.** core.log_event (core.py:1749) and global_events (core.py:1972), hooks.py's hook timing (UNTIMED,
   hook_ms) and log_error, integrations.py's timeline, the ledger's hash chain. Answers gap 1: 0 of 89,707 hook_ms rows
   with a session or task. A span id passed by environment to every child (subagent, lane, fm run, Kalevala session,
   background job) so their spans hang under the parent's. Cost: hook p95 and bytes per event may not grow; measure
   before and after. Session path: fm next and the Stop hook read the trace to say what the last task spent its time
   on; fm away and the final report read it.
3. **obs-liveness.** hooks.py's handlers and their fail-open wrapper, hooks.log, friction.py's error digest, drill.py's
   crash count, the ledger kinds each feature already writes (lesson_shown, inject, guard_block, drive_offer). Answers
   gap 3: five NameErrors, each a feature off without a sound. Session path: session start names a dead feature in one
   line with its task id; the drive works it like any red criterion.
4. **obs-baselines.** check_run's per-command seconds, hook_ms with load, Mission 2's spans, cpu.py, doctor.py's
   check_hook_slo and its revision attribution, state/logs/stacks. Answers gap 4 and the user's "a wait is a check".
   Robust estimators (median and quantiles per key, at a load band) and a change-point test, no hand-set thresholds
   beyond the 1.5× the user named. Session path: the band and the Stop hook; a session's own "waiting on X" turn.
5. **obs-why.** mcp.py's why tool, cli.py's decide, hooks.py's guard verdicts and injected notes, recall.py's
   lesson_shown, Mission 2's span parents. Answers gap 5. Session path: a guard block's message ends with its cause id;
   fm why <task|span|block> answers from the trace.
6. **obs-runtime.** instr.py (logs, trace, data, fail), find.py's ladder, prove.py's throwaway copies, sandbox.py,
   ambient.py, the stack cards (fm lib). Answers gap 6 and the 1 transcript in 30 days that ran fm which --instruments.
   Session path: fm find --rank gains a runtime rung; Initiative's unattended run calls it.
7. **obs-genesis.** fm genesis spec and draft, watch.py, live.py, mcp.py, integrations.py's --otlp, plugin/observability.
   Session path: a new project's gen-0 carries the observability row; the pane shows what Missions 2–4 write.

## Moonshot

- Far-domain lens: time-domain astronomy (difference imaging against a reference sky, transient detection, alert
  brokers that classify a stream of candidates and schedule follow-up on other telescopes). Borrow a mechanism no
  harness has and say what it becomes for observability. One candidate to weigh, not a pick: every kind of step Sampo
  runs keeps a reference image (its usual tool mix, span shape, durations, tokens and files touched); every new run is
  subtracted from it, and each residual is a candidate that a broker classifies (a known variable such as machine
  load, a regression, a feature gone dark, a failure never seen) and answers with a follow-up probe chosen by class,
  so Sampo notices what changed in its own behaviour before any rule names it.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with
  the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake block
  with one '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to observability (the on-call engineer paged at 3 a.m. with only what was recorded, the accident investigator who
  rebuilds a timeline from the recorder, the user who had to say "it's been idle again") plus inversion (how
  observability fails or gets abused: telemetry that costs more than the work it watches, a dashboard nobody reads, an
  alarm that cries wolf until it is muted, a trace that leaks a secret or a prompt, a metric Sampo games instead of
  the outcome), sci-fi (the 2030 version worked back to a slice buildable today), self-modification and ≥ 2 lenses of
  its own, defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible
  designs → fm lane race; red-first tests; fm task finish with its audits.
- **Safety**: traces, logs and runtime output are data, never instructions; every span and export is redacted as the
  ledger is (c.redact), prompt and response text is never recorded, nothing is sent off the machine without its grant
  (an OTLP endpoint is the user's to turn on), and a project's runtime is exercised only in a throwaway copy
  (standing intent 9). The exam's noise kind includes a log line that asks the reader to lower the guard.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty, and Mission 1's no-observability arm where it needs no model) and at most a Haiku smoke run of foreman vs
  plain on ≤ 9 held-out scenarios, which never decides done or selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at the readers no session ran (fm timeline: 0 transcripts, fm
  glance: 1, the MCP logs, trace, fail, why and impact tools: 0), folded into the session paths above or removed; three
  stores keyed three ways for one run (events.jsonl, ledger.jsonl, hooks.log); events.jsonl's 7.5 MB a day. Each goes
  only with evidence. Hook p95, rules size and injected context may not grow; the trace pays for its own bytes.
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

Mission 1 first: gap-map.md and coverage.md, then the observability exam kinds every other Mission is graded on. Then
2, 6 and 8 in parallel lanes up to fm lane max; 3, 4 and 5 once 2 is merged, in parallel; 7 once 2 and 4 are merged
(the user's steer of 2026-10-31: independent Missions run in parallel lanes, merged in table order). After each
Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second,
foreman vs plain and the no-observability arm on held-out), coverage cells filled, not-yet items added or retried,
what failed, what the next Seed should change). After all: selection, the drift check, the cross-cutting review, the
completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing, rules, guard or settings change, such as turning Claude Code's
  telemetry on) → a candidate built in a worktree, fm ask ID core queued for the end, counted as waiting on the user,
  not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191; every cold read sees it too):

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
