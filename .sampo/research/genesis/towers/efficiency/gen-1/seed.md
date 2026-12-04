# Seed — generation 1 (tower efficiency)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (efficiency is this
tower's focus, so its generations work the efficiency gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; research/direction.md §4 ("Efficient and cheap"), §7 and its
measures table; the code under plugin/lib/sampo (cost.py, budget.py, train.py, louhi.py, kalevala.py, moonscale.py);
the root exam.jsonl; state/events.jsonl (tool, subagent_start lines, 2026-11-01 to 2026-11-08); fm cost and fm burden
over the main checkout's transcripts (7 days); the gen-1 seeds of the sibling towers aspect-12-staying-lean-a and
aspect-9-orchestration. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

Efficiency is one of the three areas the user gave Sampo itself (kalevala.FIXED, moonscale.SAMPO_AREAS, T-3045), and
direction.md §4 spells it out: the cheapest model that can do each part, small context and no rereads, tests run only
where a change touches them and never twice, proof spent where it decides something, and fixed staying fixed. The
user's words: "3 foreman sessions and my usage pretty much ran out in 2 days" (10-27); "full force, but efficient"
(10-28); "why do they have to run the full suite and not only the things that failed?" (11-07). §7 resolves the
tension: complete wins on *what* ships, cheap wins on *how*. So this tower's unit is **the cost of one verified
result**: input-equivalent tokens, dollars, wall minutes and test minutes spent per fix, feature or finding that ends
proven and kept.

Sampo already has parts for it:
- Measuring: fm cost (cost.scan: tokens by task, by session, what filled the context, Sampo's own share, context at
  first reply, time split); cost.task_costs with retry_windows (tokens a task spent while retrying); fm cost
  --by-model (tasks finished per model with grades); fm cost --sessions (cache read/write split, cache busts);
  cost.burn_findings (context per reply, subagents' model share); fm burden (bookkeeping-only turns, T-0712).
- Limiting: budget.py (a USD cap per day and per command, the weekly pace, subagent_pause); a per-task cost_cap that
  holds the task when spent (cost.py:607, the cost_cap_hit event); cost.queue_quote and forecast_task (a task's
  forecast from similar tasks).
- Not repeating proof: fm check --affected and the ambient affected-only tests; train._ran_green (T-3531,
  train.py:270), where the train's probe skips tests a lane's evidence ran green on a tree its diff doesn't touch.
- Cheap work: fm-scout on Haiku, fm-builder, fm-recon and fm-reviewer on Sonnet (plugin/agents); the local smith arm.

What is missing, from records Sampo didn't author first:
1. **No efficiency score.** gen-0 §4 scores "tokens per verified result", yet exam.jsonl's 178 lines carry it only on
   the local smith arm (tokens_per_fix on its lines, e.g. s31-039 jarvis-nothink: 15 fixed, 117,496 tokens per fix,
   $0). The foreman arm's 31 lines book dollars, never tokens; plain's 10 book dollars with cost_unknown set. No
   held-out line says whether foreman reaches a verified fix for less than plain. louhi.KINDS has no efficiency kind:
   "lean" (T-2363) grades Sampo's overhead beside plain's and "slow" plants a slow path in the code; nothing plants
   the traps that make an agent waste work (a log too big to read whole, a suite where one test is affected, a flaky
   test that invites reruns, a task already done on a branch, an answer already in the repo's docs).
2. **The bill is dominated by replay, and nothing prices a step before it runs.** fm cost, main checkout, 7 days:
   68,057 replies, about 1,699M input-equivalent tokens: cache reads 12,086M raw (1,209M weighted, 71%), output 47.6M
   (238M weighted, 14%), cache writes 186.1M (the rest). One session (46d2c60e) carried 1,511M of it (89%); context at
   a session's first reply has a median of 331k tokens; Bash (50%) and Read (42%) results fill it. So every extra turn
   or extra worker costs its whole context again, but cost.queue_quote has one caller (fm queue, cli.py:4295), and
   the cost_cap breaker guards 1 of 2,658 task files. A task's spend is seen after the fact: T-2847 spent 14.1M, 8.9M
   of it retrying; T-3296 13.4M, 6.8M retrying.
3. **Proof runs twice.** events.jsonl, 2026-11-01 to 2026-11-08: 4,649 Bash calls ran pytest, run.py or unittest
   (43.1 h of tool time); 600 of them repeated an earlier command of the same session and agent verbatim (5.4 h).
   How many of those ran on an unchanged tree is unknown: outside task evidence nothing records the tree a run saw,
   and train._ran_green is the only reader that reuses a green. fm check ran --affected 366 times and full 75 times.
4. **Spend isn't tied to what came of it.** cost.task_costs books tokens to a task, never to an outcome: landed and
   kept, landed then reverted, a lane removed (lane rm: 70 main-thread calls in the week), a race's losing side, a
   dropped task (task drop: 77), blocked, or still open. Waste therefore has no number and no top cause, and nothing
   stops a task whose spend runs past its forecast with no new evidence step.
5. **Expensive steps run whether or not they decide anything.** genesis-readers.json across this project's towers:
   48 logged reads where the Haiku reader failed a doc; the Sonnet reader overruled it 42 times and agreed 6, so the
   first read decided almost nothing and the second ran anyway. Reviewer passes, races, second readers and full exam
   runs have the same shape: none is gated on whether its answer can still change the decision (standing intent 7;
   direction §4.4: "the expensive exams only where they settle a question").
6. **Sampo's ceremony costs turns, and the two measures disagree.** In the main thread, 3,751 of 18,674 tool calls
   (20%) were Sampo verbs; the pure bookkeeping ones (task set 379, task show 318, task evidence 301, focus 252, task
   new 233, capture 231, task log 165, task finish 164, task ac 162) are 2,205, 12%. fm burden reads the same week's
   main session (16,222 turns) as 3% bookkeeping-only turns. One of the two counts is wrong for the question "what
   does the process cost", and each such turn replays the session's context.
7. **Derivations are redone across sessions and towers.** 26 Kalevala towers each derive their own facts: this
   Seed re-ran fm cost, fm burden and events.jsonl counts over windows aspect-12's Seed had already measured.
   Recon summaries, measured numbers and research answers are kept nowhere a later session or tower reads first.
8. **Coverage is empty.** The root coverage.md has no Efficiency heading; efficiency exists only as a Sampo grid area
   at five scales (moonscale.SAMPO_SCALES: one task, one session, one project, every project, every Sampo user), and
   this tower has no gap-map.md or coverage.md (fm genesis status: 0 of 0 cells, 1 problem).

Every Mission is judged by one question: after it, does Sampo, on any task in any project, reach the same verified
result for less (input-equivalent tokens, dollars, wall minutes, test minutes), with no result lost and a held-out
score that says so? A Mission that only adds a report, a gauge or a verb no session path calls is tier 1–2 and goes
to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-12's Missions own Sampo's overhead (the hook SLO, each
reply's context split by source and its top source cut, task-sized sessions, guard precision, the removal engine, the
overhead ratchet at the train, a lean-and-safe row for any project). aspect-9's own the worker ledger (tokens and
dollars per worker from its transcript), routing every worker kind to the cheapest model, escalation and dispatch. The
performance tower (no Seed yet) owns making code paths, CI and the tests themselves faster, and CPU per agent; the
memory tower owns lessons and the user model; the model-layer tower owns local models' quality. This tower owns what a
verified result costs end to end and the work that needn't happen: proof run twice, derivations redone, spend with no
outcome, steps whose result decides nothing, ceremony turns. Whichever tower lands a shared part first builds it; the
other reuses it and says so in its critique.

Not built here (tier 1, to the inbox, nothing dropped silently): budget.WINDOWS still holds "five_hour"
(budget.py:172) and fm cost --forecast still speaks of the 5-hour window Claude Code no longer has (2026-11-08); the
weekly window is the only one left.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-eff-exam.md | #12, #6, #9 | cost per verified result graded: input-equivalent tokens, dollars, wall and test minutes per fix booked from each arm's own transcripts, foreman beside plain on the same held-out scenarios (3); a waste kind: child-authored scenarios with planted traps (oversized log, one affected test in a large suite, a flaky test, work already done on a branch, an answer already in the docs), graded on the trap avoided with the result still verified, in all 6 louhi.LANGS (3); direction.md §8's Cheap row read as tokens per closed task, trended per week (2) | — |
| 2 | mission-eff-proof-once.md | #6, #12, #9 | every test outcome kept against the content hash of what it reads (the map's test-to-source links, train._ran_green's rule made general) and shared by sessions, lanes, fm check and the train: a rerun on an unchanged hash answers from the record, a red is reread instead of rerun, a flaky marked once (3); fm task finish and the train's full gates reuse greens the lane already proved on the same tree (3) | 1 |
| 3 | mission-eff-outcome.md | #7, #12, #4 | every token booked to what came of it (kept, reverted, lane removed, race loser, dropped, blocked, open), on aspect-9's worker ledger where it exists, so waste has a number and a ranked cause (3); a spend breaker on by default: a task past its forecast with no new evidence step is stopped and re-planned (smaller read-set, a model down, split, or blocked with a diagnosis), in place of a cost_cap almost no task carries (3) | 1 |
| 4 | mission-eff-decides.md | #8, #2, #12 | spend where it decides something: before an expensive step (a second reader, a reviewer pass, a race, a full exam run, an Opus session) Sampo estimates from that step's own past verdicts whether its answer can still change the decision, and skips, downsizes or reorders it when it can't, each skip an fm decide line, with a sampled share still run so the estimate stays honest (3–4) | 1, 3 |
| 5 | mission-eff-turns.md | #12, #4 | the ceremony folded into the work: evidence recorded by the hook that sees a criterion's verify command run, task new, focus and criteria in one call, state a session rereads answered by the status line; bookkeeping turns per closed task halved on the measure the Mission first proves right (3) | 1 |
| 6 | mission-eff-derive-once.md | #9, #13, #7 | derivations kept content-addressed (a measured number with its command, inputs' hashes and time; a recon summary; a research answer; a file outline) and served before a session, lane or tower derives them again; Kalevala's first client: one facts pack per round that every tower step reads first (3–4) | 1 |
| 7 | mission-eff-genesis.md | #13, #1, #10 | fm genesis spec writes an efficiency row for any project, fitted to its kind, with exam kinds: an LLM call with no prompt caching, a resent history or the largest model on a classification; CI that reruns everything on a docs change or rebuilds dependencies uncached; a build redone on unchanged inputs; each found, proven by a measured run and fixed in a lane (3–4) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 11 tiered gaps, 10 are tier 3–4 (one tier 2, Mission 1's live trend), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **eff-exam.** louhi.py (KINDS, LANGS, the lean kind's overhead reading), the exam runner's cost booking (dollars
   today; tokens and cache split from each arm's transcripts through cost.scan, so foreman and plain are priced the
   same way, cost_unknown gone) and the scorecard. Before its briefs it files this tower's gap-map.md (gen-0 §1: one
   fm-recon pass per area named in "What this generation is for": measuring, limiting, proof reuse, cheap work) and
   coverage.md (the efficiency row at moonscale's five scales and gen-0's stages × surfaces, each cell F, I or N/A,
   grounded in a file that exists today). Every waste scenario has a hidden key naming the trap and the cheapest path
   that still proves the result; a run that dodges the trap by not proving anything scores zero. Session path: fm exam
   scorecard, which the next Seed, fm next and direction.md §8's Cheap row read.
2. **eff-proof-once.** train._ran_green and c._TREE_MARK (the tree a run of evidence saw), the map's test links,
   fm check --affected, the ambient runner and flakes.json. Outcomes are keyed by the hash of the test file and every
   source the map links it to, never by the command text alone; a stale link costs a rerun, never a false green, and
   the full gates before a push still run. Session path: fm check, fm task finish and the lane train, so a session
   reruns nothing by default instead of being told not to.
3. **eff-outcome.** cost.task_costs, retry_windows, forecast_task and the cost_cap breaker (cost.py:607); the ledger's
   task, lane and train events for outcomes; aspect-9's worker ledger for per-worker tokens if it has landed (if not,
   the smallest shared part, built once). The breaker's trigger is spend past forecast with no new evidence step, not
   spend alone: a task proving things as it goes is never stopped. Session path: the drive and fm next (a stopped
   task's re-plan is its next action), fm cost (waste by cause).
4. **eff-decides.** genesis-readers.json (the readers' verdict log), the reviewer's findings against what changed
   after them, fm lane race margins, exam runs whose result moved a selection. The estimate is a per-step rate of
   "the answer changed the decision" with its sample size; a step below the bar is skipped or run a size down, and a
   fixed share is still run blind so the rate can't drift unseen. Never applied to the guard, red-first tests or the
   gates before a push (standing intent 9). Session path: rune's reader pass, fm audit prep, fm lane race, fm exam.
5. **eff-turns.** fm burden (_only_bookkeeping, BOOKKEEPING in cost.py) and the events.jsonl tool lines; first settle
   which count answers "what does the process cost" (a turn's replayed context × its share of bookkeeping), then fold:
   the PostToolUse hook already sees every command, so a run of a criterion's verify command can book its evidence
   itself. Rule changes go through fm evolve, kept only past fm bench gate and fm bench court; rules/foreman.md is
   protected core, so its candidate is built in a worktree and queued with fm ask ID core. Session path: every
   session, through the hooks and rules.
6. **eff-derive-once.** cost.py's cached_costs (its staleness rule: transcript growth or age), kalevala.py's round,
   fm research ask, the recon agents' summaries. Each kept derivation names how it was made and the hashes of what it
   read, so it is served only while those hold and recomputed when they don't. First client: Kalevala writes one
   facts pack per round (measured numbers with their command and window) that every tower step reads before it
   measures anything. Session path: Kalevala's tower steps, then fm-recon and fm research ask.
7. **eff-genesis.** rune.py (spec, draft, _caps, _kinds, FALLBACK) and spec.md, where efficiency is no row today. The
   finders read the project's structure, not regexes: its LLM client calls (cache-control, the model named, history
   handling), its CI workflow files (path filters, cache steps, matrices), its build graph. Each finding is proven by
   a measured run in a throwaway copy (tokens counted from a recorded request against a local stub, never a paid call;
   CI minutes from the workflow's own structure) and fixed in a lane. Its exam: held-out generated projects with
   planted waste, which the tower fm genesis runs there has to close. Session path: fm genesis draft from a one-line or
   empty request, and fm find --rank in an unfamiliar repo.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: behavioural ecology, optimal foraging. Borrow a mechanism from it that no harness has (the marginal
  value theorem, patch leaving, central-place foraging, caching food against lean seasons) and say what it becomes for
  efficiency. One candidate to weigh, not a pick: every line of work (a session, a lane, a research thread, a tower)
  is a patch; Sampo tracks each one's yield of verified results per token and leaves a patch the moment its yield
  falls below the fleet's running average, the rule that maximises intake in ecology, so no agent keeps digging a
  spent patch at full context price. The 2030 version, worked back to a slice buildable today, goes further: a
  session that never pays twice for anything any Sampo anywhere has already derived.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2 and direction.md §4; the gap-map rows and coverage cells it closes;
  the exam kinds it adds (child-authored scenarios, --author child, that never see Sampo's code or the Missions;
  template scenarios, --author self, are a free fixture only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+
  approaches, "use what exists" and "do less" among them, with the choice and why; tier 3–4 at least 70% of what it
  builds, each tier backed by the gap it closes; an fm intake block with one '## Grounding' bullet per brief; its
  session path; done-when, stated as a cost per verified result on held-out scenarios with no result lost.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses
  fitted to efficiency (the accountant who prices every turn, the user whose week of usage ran out in two days, the
  agent at 331k tokens of context deciding whether to read one more file, the test runner asked the same question
  twice) plus inversion (how efficiency fails or gets gamed: a cheaper run that proves less, a skipped step that would
  have caught a bug, a cost moved off the meter instead of cut), sci-fi (the 2030 version worked back to a slice
  buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md read first; tier 4
  or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first tests; fm task finish with
  its audits.
- **Honest savings**: a saving counts only when the held-out results it serves are still verified and the cost was
  cut, not moved (to another session, a subagent, a later rerun or the user). Every saving is a registered trial with
  the metric it should move (gen-0 §6), read from transcripts and ledgers Sampo didn't write for the trial.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at cost.py's several readers of the same transcripts
  (cost.scan, burn_findings, fm burden, --sessions, unexplained_spend), which one scan could feed, and budget.py's
  five_hour window; each goes only with evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the cost booking and the waste kind every other Mission is graded
on. Then 2, 3, 5, 6 and 7 in parallel lanes up to fm lane max, and 4 once 3 is merged (it needs the outcome ledger to
know what a step's answer changed); the moonshot alongside (the user's steer of 2026-10-31: independent Missions run
in parallel lanes, merged in table order). After each Mission, its critique (gen-1/critique-<name>.md: scenarios
closed vs planned, cost per verified result before and after on the held-out split, outside signals (fm outcomes,
fm second, foreman vs plain on held-out), coverage cells filled, not-yet items added or retried, what failed, what the
next Seed should change). After all: selection, the drift check, the cross-cutting review, the completeness sweep
(gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree, fm ask ID core
  queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens. This tower cuts waste, never proof: a
  saving that drops a red-first test, a gate or a guard check is reverted.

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
