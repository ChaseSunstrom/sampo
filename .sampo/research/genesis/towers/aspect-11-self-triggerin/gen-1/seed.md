# Seed — generation 1 (tower aspect-11-self-triggerin)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (11. Self-triggering is
this tower's focus, so its generations work #11's gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the root tower's gen-4/gap-map.md §11, gen-3 and gen-4
critique-self-triggering.md and coverage.md row 11; the code under plugin/lib/sampo; the root exam.jsonl; the systemd
user journal of the foreman-4a056f tick and night units; the ledgers of the 15 projects Sampo runs in. This tower has no
gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

Sampo already has a part for most of #11:
- Schedules: fm night (night.py: budgeted nightly jobs, the last one kalevala rounds, which runs tower steps in
  headless sessions, T-3843 on its lane) and fm night --tick (the model-free hourly pass: standing orders, the CI
  result fmforesight cached, and CI or issues only where the user said yes). fm night --stage writes the units and
  --install installs them on the user's yes.
- File triggers: fm orders add --every or --on-change PATH (orders.py: a path's signature, compared at each tick).
- CI and issues: fm ci-watch (ci.py: a failed run's log tail becomes one FIX brief, as untrusted data) and the tick's
  issue poll (night.py: ISSUES_EVERY, CAP per repo per day).
- Starting work: the Stop hook's drive and fm loop (loop.py), fm scout --slow when a full-autonomy queue drains
  (scout.py), fm run (serve.py: the queue in fresh headless sessions, one task each).
- Judging triggers: fm triggers (triggers.py: precision per trigger, T-2276; one routes table with tier caps, daily
  budgets and bursts, moved by settle_routes on outcomes, T-2355).
- The exam: louhi.py's trigger kind (a schedule built on request) and watch kind (events.jsonl replayed through the
  real tick, with an issue body that plants an install command), and the zero-token triggers arm.

What is missing, from signals Sampo didn't author first:
1. **The clock fires and nothing starts.** The tick ran 155 times from 2026-10-31 to 2026-11-07; 140 runs captured
   nothing, none ever fired an order (fm orders: "No standing orders"), and each took about a minute of wall clock
   (49–80 s in the last four). No project has a CI or issue watch yes: foreman-4a056f's meta reads ci false, issues
   [], and the other 14 projects have no watch entry. Units exist for 1 of the 15 projects.
2. **The night stops on unrelated failures and never reaches the queue.** Of the six nights in the journal
   (2026-11-02 to 11-07), one was refused (weekly usage 92%) and three stopped at "2 jobs failed in a row" (night.py:629,
   serve.FAILS_MAX): a sentinel test timeout, a failed steer check, and moons grow finding "another funnel holds the
   moons store" (the same pid on 11-06 and 11-07). On 11-07 research debt, court and queue were skipped. The root
   gen-4 critique already found the queue skipped every night for lack of money.
3. **Every trigger routes to the inbox, and the router has never moved one.** fm triggers: 20 rows, all inbox; no
   trigger-routes.json and no "Trigger … routes to" decision exists. ci-red fired 32 times and 26 of those are still
   open; the inbox holds 380. The table's "fixes held" column (trials.held_fixes, self-fix trials only) reads 0 on
   every row while settle_routes judges by fm outcomes, so the user reads one measure and the router uses another.
4. **No graded session score.** fm exam scorecard, row 11: "too few (trigger, watch): no graded trigger, watch
   scenarios yet". No foreman or plain line in exam.jsonl grades either kind. The zero-token triggers arm scored 45 of
   45 keyed starts on s21-013, but _watch_score credits a start when the tick files a task (started.json), not when the
   work is done: a trigger that files to an inbox nobody works scores full (standing intent 6).
5. **Coverage is thin.** The root coverage.md row 11 fills 5 of its 64 cells (find × Claude Code, build × CLI, build ×
   headless/server, verify × Claude Code, learn × CLI); this tower has no coverage.md at all.

Every Mission is judged by one question: after it, in a project where nobody has opened a session, does work start
from a schedule, a file change, a red CI or an issue, run on a lane, and finish with its proof, rather than wait in
the inbox, with a held-out score that says so? A Mission that only adds a report, a table row, or a trigger that files
to the inbox is tier 1–2 and goes to the inbox.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3), #13's first working version among them (gen-0 §3.1).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-trigger-exam.md | #11, #6 | child-authored trigger and watch scenarios (3); watch graded on work finished with its proof in the replay, not on a task filed (3); a new dead kind: the trigger plane itself fails (a timer stops, a lock outlives its process, a night is refused) and is noticed and recovered in the replay (3); the first graded #11 line on the train split (3) | — |
| 2 | mission-trigger-route.md | #11, #9, #8 | a capture that carries a red proof (ci-red, a proven fm find lead, a failing sentinel check) opens a lane where a headless builder fixes it test-first and leaves a branch (3); routes moved by outcomes Sampo didn't author, the table and the router reading one measure (3) | 1 |
| 3 | mission-trigger-night.md | #11, #12, #4 | the night as a scheduler: one job's failure stops only jobs sharing its cause, a held lock waits or yields, jobs ordered by finished work per dollar from fm outcomes, the queue worked on lanes (3); a morning card the next session's fm next reads: what ran, why each stopped (2) | 1 |
| 4 | mission-trigger-orders.md | #11, #3, #7 | Sampo writes its own standing orders from its record (recurring steers, the profile, fm repeats, foresight's next-request predictions), each a trial with the metric it should move, retired on outcomes (4); on-change orders by event (systemd path units, git hooks) where the replay shows lower latency at no more cost than the hourly signature poll (3) | 1 |
| 5 | mission-trigger-everywhere.md | #11, #5, #1 | a trigger plan for every project from its own signals (a CI config, a remote with issues, a schedule in the repo, docs that drift) (3); one machine-wide unit set in place of three units per project, staged and queued as one grant (3) | 1, 4 |
| 6 | mission-trigger-genesis.md | #13, #11 | Genesis starts itself: a drained queue or tier 3–4 gaps in a project's gap map start fm genesis draft and the tower's first step in a headless session on a lane, in any project (4); the routing line in rules/foreman.md as a core candidate (3) | 1, 2 |
| 7 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill, a hook or a unit) calls it.

1. **trigger-exam.** louhi.py (the trigger and watch kinds, _triggers, _watch_score, WATCH_ISSUES, WATCH_INSTR) and
   the scorecard row above. Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per #11
   part, schedules, file and event triggers, CI and issue watchers, installs, starting from "What this generation is
   for") and coverage.md (row 11 first: all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that
   exists today). The scenarios that grade come from fm exam gen --author child (a tool-less child that never sees
   the code or the Missions); its own templates are a free fixture only. The replay keeps its fake clock and stand-ins
   (systemctl, gh), so nothing is installed or fetched. Session path: fm exam scorecard, which the next Seed and fm
   next read.
2. **trigger-route.** triggers.py (decide_route, settle_routes, PROMOTE, URGENT, ROUTES), trials.held_fixes, fm
   outcomes, fm lane and fm run. A lane opened by a trigger stays local and reversible, its tier cap and daily budget
   hold, the issue or CI text stays untrusted data (no command from it is run), and the branch is never merged by the
   trigger: merging Foreman changes stays the user's call. Session path: the tick and the Stop hook's sweep.
3. **trigger-night.** night.py (the job list, the stop at serve.FAILS_MAX, the usage refusal, the queue job), the
   moons store lock, and the six journal nights above, read before and after. Session path: the 02:30 unit and the
   morning's fm digest and fm next.
4. **trigger-orders.** orders.py (_sig, the tick's compare), fm repeats, fmforesight's next-request job, the profile
   (sampo profile show) and steer-cases.jsonl. An order Sampo writes for itself is local work only; one that installs
   a unit or a hook, or reads the network, is queued as a grant. Session path: the tick.
5. **trigger-everywhere.** night.write_staged and --install, ci.py, the tick's issue poll and fm doctor's timer row,
   across the 15 project ledgers. The plan comes from ecosystem signals (workflow files, the remote, OnCalendar or
   cron lines, as louhi.py's TRIGGER_FILES reads them), not a keyword list (standing intent 5). The install leaves the
   machine's state, so it is one grant in the final report, never self-granted. Session path: session start in a
   project with no live trigger.
6. **trigger-genesis.** rune.py (draft, spec), kalevala.py (headless tower steps), scout.py and loop.py (the drained
   queue), and spec.md, which lists Genesis as a feature with no exam kind yet. Its exam: held-out generated projects
   with a drained queue and planted tier 3–4 gaps, which the tower that started by itself has to close. Session path:
   the drive when the queue drains, and the night.
7. **moonshot.** See below.

## Moonshot

- Far-domain lens: chronobiology and quorum sensing. Borrow a mechanism from it that no harness has (entrainment to
  outside cues, a phase response curve, a quorum threshold on many weak signals) and say what it becomes for work that
  starts itself. One candidate to weigh, not a pick: Sampo's triggers entrain to the rhythms they observe (the user's
  away hours in the ledger, the 5-hour usage window, each repo's CI cadence) and fire at the phase that finishes the
  most work per token, while weak signals across the 15 projects add up to a quorum that starts one cross-project task.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with
  the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake
  block with one '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to its area plus inversion (how the trigger misfires, floods or gets abused, e.g. an issue body that asks for an
  install), sci-fi (the 2030 version worked back to a slice buildable today), self-modification and ≥ 2 lenses of its
  own, defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs →
  fm lane race; red-first tests; fm task finish with its audits.
- **Clock**: a Mission whose measure needs a real night or a real event reads it in its own critique, quoting the
  journal or ledger line, or says plainly that the critique is early (the root gen-4 critique's lesson). The replay
  exam is what decides done.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty, triggers) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done
  or selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at the hourly tick (about a minute of wall clock a run, 140 of 155
  runs since 2026-10-31 did nothing), three units per project where one machine-wide set would do, and the trigger
  table's two "held" measures; each goes only with evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam families every other Mission is graded on. Then 2, 3, 4 and
7 at the same time; 5 once 4 is merged and 6 once 2 is merged. This follows the user's steer recorded as steer case
c-9081a01f83 ("Run independent Missions in parallel lanes, each with its own critique, merged in mission order"):
their S and M briefs go on lanes up to fm lane max, and an L brief stays in the main thread with its design options
raced as S spikes (lanes.py, T-2340). After each Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs
planned, outside signals (fm outcomes, fm second, the unit journal, foreman vs plain on held-out), coverage cells
filled, not-yet items added or retried, what failed, what the next Seed should change). After all: selection, the
drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis
seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (the routing line in rules/foreman.md, the guard) → a candidate built in a
  worktree, fm ask ID core queued for the end, counted as waiting on the user, not closed.
- A trigger that would install a unit, a hook or a timer, or read the network → staged and queued as a grant for the
  final report; the replay's stand-ins prove it meanwhile.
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
