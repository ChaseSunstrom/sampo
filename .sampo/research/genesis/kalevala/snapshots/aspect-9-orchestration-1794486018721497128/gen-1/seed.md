# Seed — generation 1 (tower aspect-9-orchestration)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (9. Orchestration is this
tower's focus, so its generations work #9's gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's gap-map.md §9, gen-3 and gen-4 gap-map.md §9 and
coverage.md row 9; gen-4 review #2 and gen-3 review #23 (worktree isolation refusing builders' commands, lease and
evidence failures inside worktrees); the code under plugin/lib/sampo (lanes.py, train.py, serve.py, kalevala.py,
session.py, bus.py, split.py, budget.py, cost.py, models.py) and plugin/agents; this project's ledger.jsonl, route.json
and brief index; the root exam.jsonl. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

gen-0 §2 #9: it spawns, briefs, checks and merges its own subagents and lanes, picks the cheapest model that can do
each part, and recovers stopped ones. Sampo already has a part for each of those verbs:
- Spawn: fm lane new, --spike and race (lanes.py: git worktrees, one active task each) under fm lane max
  (builders_cap); the fm-builder, fm-reproducer, fm-recon, fm-reviewer, fm-debugger and fm-scout agents
  (plugin/agents); fm run (serve.py: the queue in headless `claude -p` sessions, --parallel, stall-kill, quarantine);
  fm session (session.py: detached claude, codex, gemini and opencode sessions); Kalevala (kalevala.py: one headless
  session per tower step, SESSION_K = 4 a round, held after two failures, T-3843; this Seed is written by one).
- Brief: fm lane brief (builder_brief, brief_ready: the Agent line with model and effort by tier); fm task split
  (split.py: an L task's independent file groups as child tasks).
- Check: fm lane verify (_verify), fm lane precheck, the post-merge checker (pm_verify, pm_revert), fm lane race,
  score and pick (cross-run tests, taste).
- Merge: fm lane merge and land, fm lane train (train.py: one gate run, bisects a red), fm pr train.
- Cheapest model: model_route and route (lanes.py: sonnet by default; a probe one model down on a stable fifth of task
  ids, promoted when the probes' rework rate stays within 0.1 of the pick's; route.json), fm budget, fm cost --by-model.
- Recover: stopped and stalled (lanes.py: the builder's process ended; no file, commit or ledger event for
  FM_STALL_MIN), stop_causes and recover (one recovery per cause up to RECOVERIES_MAX, then blocked), fm lane resume,
  fm lane andon.
- The exam: louhi.py's parts kind (three planted defects in one request) and lanes kind (three lanes stopped at planted
  points, recovered by cause: a zero-token drill, T-2362).

What is missing, from signals Sampo didn't author first (counted 2026-11-08 from this project's ledger, 62,157 lines,
its brief index and route.json):
1. **Stops are marked and almost never recovered.** The ledger holds 72 lane_stop events (38 guard, 34 refused) and 2
   lane_recover. Of the 119 open tasks active on a lane, 58 carry a lane_stop mark and 1 has a recovery on its brief;
   19 more lanes read done and sit unmerged. The exam's lanes drill scores 27 of 27 recovered for the lanes and oracle
   arms on s21-013, so it grades a recovery the real lanes don't get: a check that measures the drill, not the work
   (standing intent 6).
2. **Sampo can't see its own workers.** Only 22 of the 119 active lane tasks record a builder process (builder_proc),
   and that process is the main session's (stop_causes' own docstring: "a live one proves nothing"), so a builder that
   died inside an Agent call has no cause and nothing recovers it. 175 worktrees exist (96 made by the Agent tool, 76 by
   fm lane); 50 of the 119 active lane tasks were last touched on 11-06 or 11-07. "Active" is a task's status, not a
   worker at work.
3. **The cheapest model is chosen blind to cost, for one worker kind, with no way up.** route.json picks haiku for S
   and M lanes (provisional since 11-03 and 11-05) on 5 and 6 probe lanes reworked 0 times, and rework is a measure
   Sampo writes itself (a later FIX, a revert, a lost outcome). fm cost --by-model books 156 of the 157 tasks finished in
   the last 7 days to Opus 5.5, the main session's model (the other to "unknown"), so no lane's model or spend reaches the router or the user. Five
   of the six agents keep the model their frontmatter pins (sonnet for recon, reviewer, debugger and reproducer; haiku
   for scout) whatever the part. Nothing escalates within a task: a lane red at its gate on haiku gets no retry a model
   up with the failure attached (no escalation in lanes.py, serve.py, kalevala.py or models.py). The local models that
   models.py reaches (for_purpose, resolve_use) never take a lane: route's MODELS is haiku, sonnet, opus.
4. **The main thread is the orchestrator, by hand.** fm run, the headless queue worker, has started once in this
   project (one serve_start event); builders are launched from the main session's Agent calls, so the fleet stops when
   that session ends, compacts or waits. Kalevala schedules tower sessions with its own waves and hold rule, apart from
   fm lane max and the lane slots (_slots). Parts aren't split: no split event in the ledger, and fm task split is
   offered only on L tasks.
5. **Brief size decides landing and nothing acts on it.** fm lane stats: briefs up to 8k characters land 98% (392 of
   401), 8–16k land 79% (180 of 228), unsized 5% (4 of 73). The train went red 35 times, a lane went red after merge 13
   times and conflicted 9 times; lane_verified appears 134 times against 375 lane_merge.
6. **No graded score.** fm exam scorecard, row 9: "too few (parts, lanes): no graded parts, lanes scenarios yet; a
   proxy: the outcome of a three-part request; delegation and model choice aren't visible to the grader". No foreman or
   plain line in exam.jsonl grades either kind.

The user's recorded steers on this aspect, each a miss to generalize, not a rule to copy: keep builder lanes busy on
queued tasks and never let the load gate starve them (T-3243), but never let builders starve the merge train's test
slots (T-3614); about 100 agents on 16 cores, with 10% CPU at 100 agents the goal of every perf change (T-3757); many
finished lanes land through one fm lane train; independent Missions run in parallel lanes, each with its own critique,
merged in mission order (c-9081a01f83); self-hosted models used to organize and structure work (c-44458c14e8). The
pattern behind them: Sampo runs its own fleet at scale, unattended, each part on the cheapest worker that does it, and
the user never has to notice that a lane stopped.

The question every Mission answers: does a request split into parts, each done by the cheapest worker that can, checked,
merged and recovered without the main session, with a held-out score that says so? A Mission that only adds a report, a
table row or a status line is tier 1–2 and goes to the inbox.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3), #13's first working version among them (gen-0 §3.1: here, Genesis's own
tower steps as the dispatcher's first client, Mission 6).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-orch-exam.md | #9, #6 | parts graded on delegation: the grader reads the run's worker ledger (which part went to which worker, model, tokens, outcome), not a three-part outcome proxy (3); lanes graded on real stops: a headless builder killed mid-lane, a guard refusal, a usage wall and a merge conflict, each recovered without the main session, in place of a drill that scores 27 of 27 while the ledger shows 2 recoveries in 72 stops (3); child-authored parts and lanes scenarios (3); the first graded #9 line on the train split (3) | — |
| 2 | mission-orch-ledger.md | #9, #12 | one worker ledger: every spawned worker (Agent builder, fm run session, Kalevala session, race side, fm session) with its task, model, effort, brief size, heartbeat, end, tokens and dollars from its own transcript, and outcome (3); liveness from a signal the worker writes itself, never the main session's process, so the 97 of 119 active lanes with no process record get a cause (3); fm cost --by-model books a lane's work to the lane's model (3) | 1 |
| 3 | mission-orch-recover.md | #9, #7 | every stop cause recovered from a session path without the main thread: refused → rebased, re-verified and landed through the train; conflict → a fresh builder on the conflict brief; dead builder → resumed headless from the lane's diff; usage wall → resumed after its reset; guard → the cause fixed or the work re-briefed inside the guard, never a self-grant (3); the 58 parked and 19 done-unmerged lanes drained, or blocked with a diagnosis (3) | 2 |
| 4 | mission-orch-route.md | #9, #8, #12 | every worker kind routed, not builders only, with local models among the choices for the parts they verify on (3); escalation within a task: a lane red at its gate retries once a model up with the failure attached before it stops (3); route evidence Sampo didn't author: the gate at merge, train reds, red after merge, reviewer findings, survival, and dollars per landed task from the worker ledger (3) | 2 |
| 5 | mission-orch-parts.md | #9, #4, #2 | a request split into parts by the code's structure (import graph, fm graph blast, co-change), each brief sized where lanes land (up to 8k: 98%), dispatched in parallel with its dependencies and integrated by one train (3–4); splitting offered on any multi-part request, not L tasks only (3) | 1 |
| 6 | mission-orch-dispatch.md | #9, #13, #11 | one dispatcher for all spawned work: lanes, fm run sessions, Kalevala tower steps and race sides drawn from one queue under one slot, CPU and usage policy, so work goes on when the main session ends, compacts or waits (4); headless builders take S and M lanes by default (3); Kalevala's tower steps as its first client, #13's first working version (3) | 2, 3 |
| 7 | mission-orch-land.md | #9, #6 | each builder's result checked by a check it didn't write before it lands (3); each train red, red after merge and conflict traced to its cause and fed back to the brief template, the router or the file claims, so the same cause doesn't recur (3); conflicts prevented by claiming files before dispatch (3) | 1, 2 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

## Shared with other towers

Read, never rebuilt (gen-0 §1: nothing gets built twice): aspect-11's mission-trigger-route (a capture with a red proof
opens a lane with a headless builder; this tower's dispatcher is what runs it), aspect-13's mission-genesis-anywhere
(recovering stopped tower steps) and mission-genesis-many (the cross-tower claim map), aspect-4's mission-carry-over
(goals carried into builder lanes without isolation refusals), aspect-12's mission-lean-ratchet (each lane's overhead
booked on its trial) and aspect-2's mission-thinking-race-default (races by default). Where one of them lands first, the
Mission here uses it and says so in its critique; where two would build the same part, the tower whose brief was filed
first builds it and the other reads it, the overlap recorded with fm capture.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill, a hook or a unit) calls it.

1. **orch-exam.** louhi.py (the parts and lanes kinds, _lanes_score, LANE_REQUESTS, _stops, PROXY, LANES_LOG) and the
   scorecard row above. Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per #9 verb:
   spawn, brief, check, merge, model choice, recovery, starting from "What this generation is for") and coverage.md
   (row 9: all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that exists today). The scenarios that
   grade come from fm exam gen --author child (a tool-less child that never sees the code or the Missions); its own
   templates are a free fixture only. Real-stop scenarios run headless builders in throwaway repos with stand-ins for
   the network, so nothing leaves the machine. Session path: fm exam scorecard, which the next Seed and fm next read.
2. **orch-ledger.** lanes.py (builder_proc, stopped, stalled, stop_causes, _newest), bus.py (proc_state, leases),
   cost.py (_by_model), session.py, serve.py, kalevala.py (_run, _charged_to), budget.py, and the transcript each
   worker leaves. One record per worker, appended where its spawner already writes (lane_builder, builder_mark,
   kalevala_act), not a second store beside them. Session path: fm lane list, the pane's lane rows and fm next's
   recovery line.
3. **orch-recover.** lanes.py (STOP_CAUSES, recover, resume, recovery_after, _conflict_brief, parked, RECOVERIES_MAX),
   the 58 parked lanes and their brief logs, read before and after, and gen-4 review #2 (worktree isolation refusing
   builders' commands, T-3058). A guard refusal that is wrong for a lane gets a candidate built in a worktree and
   fm ask ID core queued for the end; a right one gets the work re-briefed inside the guard. Session path: the Stop
   hook's sweep and the tick.
4. **orch-route.** lanes.py (model_route, route, is_probe, confirm_routes, revert_route), route.json, the six
   plugin/agents frontmatters, models.py (for_purpose, resolve_use, and the purpose tags of T-3750: a model is tried
   only for what its card says it is made for), outcomes.py and Mission 2's worker ledger. A local model takes a part
   only where the exam shows it verifies there. Session path: fm lane brief's Agent line and every spawn the
   dispatcher makes.
5. **orch-parts.** split.py, graph.py (fm graph blast), fm lane stats (_brief_chars), intake's tiering and the exam's
   parts kind. Each part's brief stays self-contained; parts that touch the same files go to one worker. Session path:
   intake and fm next on any multi-part request.
6. **orch-dispatch.** serve.py (fm run, --parallel, _integrate, stall-kill, quarantine), lanes.py (builders_cap,
   _slots), kalevala.py (step, plan, SESSION_K, _headroom, share), budget.py, cpu.py and the load gate. One queue and
   one policy: fm lane max, CPU from cgroup cpu.stat, the weekly usage share, and the merge train's test slots kept free
   (T-3614). Headless workers run under the guard and hooks they run under today; a unit or timer is staged and queued
   as a grant for the final report. Once it lands, the later Missions' S and M briefs run through it. Session path: the
   drive when the queue has work and the main session doesn't take it, and the night.
7. **orch-land.** lanes.py (merge, _verify, precheck, pm_verify, pm_revert, twins), train.py, the ledger's 35 train
   reds, 13 reds after merge and 9 conflicts, fleet-claims.json and fm bus leases. The train lands lanes as it does
   today; anything that leaves the machine waits on its grant. Session path: fm lane land and fm lane train.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: immune systems and ant colonies. Borrow a mechanism from them that no harness has (clonal selection
  with affinity maturation, marks left in the shared medium in place of a planner, a quorum that recruits more workers
  to a rich source) and say what it becomes for a fleet of workers. One candidate to weigh, not a pick: no planner hands
  out parts; workers read and leave marks on the code graph (claims, failures, landings, dollars spent per region),
  parts flow to the cheapest worker kind that has landed in that region, and a brief that landed is cloned with small
  variations onto its sibling parts, the variants that land kept.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  or grades; fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen <earlier ideas.md> with
  lenses fitted to #9, plus inversion (how orchestration fails or gets abused: a runaway fan-out, a worker that marks
  its own work done, a recovery that loops, a cheap model that passes the gate and rots later), sci-fi (the 2030
  version worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack;
  not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first
  tests; fm task finish with its audits.
- **Truth**: each critique quotes, before and after, counts Sampo didn't author for its gap (ledger events, the brief
  index, fm lane stats, fm cost --by-model, the train's reds), and foreman vs plain on held-out; a count that moved only
  because its measure changed is named as such.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty, lanes) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done
  or selection; the full exam waits for the end of the run.
- **Scale**: what works for 3 lanes has to hold at about 100 workers on 16 cores. Every new loop, poll or spawn is
  multiplied out (cost × workers × hours), its CPU measured from cgroup cpu.stat, and a gain that takes the merge
  train's test slots is a regression (T-3614, T-3757).
- **Lean** (gen-0 §6): subtract as you add. Look first at the 175 worktrees (50 of the 119 active-lane tasks untouched
  since 11-07 or before), the two schedulers one dispatcher would replace (Kalevala's waves and the lane slots), and the
  verbs a dispatcher makes redundant; each goes only with evidence. Hook p95, rules size and injected context may not
  grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam scenarios every other Mission is graded on. Then 2 and 5 at
the same time; 3, 4 and 7 once 2 is merged; 6 once 2 and 3 are merged; 8 alongside any of them. This follows the user's
steer recorded as steer case c-9081a01f83 ("Run independent Missions in parallel lanes, each with its own critique,
merged in mission order"): their S and M briefs go on lanes up to fm lane max (through Mission 6's dispatcher once it
lands), and an L brief stays in the main thread with its design options raced as S spikes. After each Mission, its
critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (the ledger counts above, fm cost
--by-model, foreman vs plain on held-out), coverage cells filled, not-yet items added or retried, what failed, what the
next Seed should change). After all: selection, the drift check, the cross-cutting review, the completeness sweep
(gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a guard rule wrong for lanes, the routing line in rules/foreman.md) → a
  candidate built in a worktree, fm ask ID core queued for the end, counted as waiting on the user, not closed.
- A worker that would install a unit, read the network or push → staged and queued as a grant for the final report; the
  exam's stand-ins prove it meanwhile.
- A fan-out that would take the merge train's test slots → held by the dispatcher, never by dropping a test.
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
