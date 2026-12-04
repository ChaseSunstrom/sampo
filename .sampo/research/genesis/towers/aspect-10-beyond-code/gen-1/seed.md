# Seed — generation 1 (tower aspect-10-beyond-code)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (10. Beyond code is this
tower's focus, so its generations work #10's gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's gen-4/gap-map.md §10 and coverage.md row 10; the code
under plugin/lib/sampo; the root exam.jsonl; the ledgers of the 14 projects Sampo runs in. This tower has no
gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

Sampo already has a part for most of #10, and finish runs some of them by itself:
- Docs: fm docs (docs.py: path and command drift, report-only) and fm prove --docs (prove.py: the repo's own CLI claims).
- Infra: fm prove --infra (infra.py: each file through its ecosystem's validator, offline); finish runs it on the infra
  files a task touched (cli.py, sinfra.for_task).
- Data: fm prove --data (dataproof.py: invariants before and after, on a copy) and fm prove --migration (migrate.py);
  finish runs both when the brief declares them.
- Ops and incidents: fm capture --incident --signal (incident.py); playbooks ops/incident and ops/data-pipeline-incident.
- Releases: fm release (release.py, Sampo's own repo only, its docstring says) and fm prove --release (relproof.py:
  built offline, installed into a throwaway prefix, its entry points run).
- Research: fm research ask (research.py: cited, fetch-checked claims) and the sampo:research skill.
- Design: fm design lint (design.py: text rules only, its own ponytail note says), sampo:directions, sampo:ui-design, fm shot.
- Other deliverables: fm check office (office.py: spreadsheets and Word files).

What is missing, from signals Sampo didn't author first:
1. **No graded session score.** fm exam scorecard, row 10: "too few (docs, beyond, package): no outside author writes
   package scenarios yet; no graded docs, beyond scenarios yet". In exam.jsonl only the oracle arm ever closed a beyond
   scenario (s21-013); no foreman or plain line closed a beyond or package one, and foreman's only close of a #10 kind
   is docs-ruby on s32-015.
2. **The exam covers 4 of gen-0's 7 areas.** louhi.py BEYOND holds four families (an SQL migration, a CI workflow,
   README examples, an incident signal) and PACKAGE is Python only (PY_ONLY). Research, design, releases outside
   Python, data work beyond a migration and infra beyond one CI file have no scenario (gen-4/gap-map.md:114 says the same).
3. **Sessions don't call it.** Across the 14 project ledgers: 0 incident events, 0 fm prove --data runs, 1 fm prove
   --release run (Sampo's own); fm prove --infra appears in 3 of 14 ledgers, where finish ran it on touched files. fm
   burden lists fm data and fm release-check as not run in 14 days.
4. **Proof is counted after the close, never asked for at intake.** core.PROOF_KINDS is read by core.unproven() over
   done tasks: the rollup holds docs 72, infra 8, data 8 and research-uncited 35 done tasks without their kind's proof
   (sampo prove --rollup). Nothing puts the kind's proof on a brief when it is written.
5. **Coverage is thin.** The root coverage.md row 10 fills 8 of its 64 cells; this tower has no coverage.md at all
   (fm genesis check: ✗ coverage).

Every Mission is judged by one question: after it, does Sampo take a non-code request (a research question, an
incident, an infra or data change, a release, a design or docs change) in a project it has never seen, know which kind
of work it is, put that kind's proof on the brief, do it end to end and close it only on that proof, with a held-out
score that says so? A Mission that only adds a report, or a verb no session path calls, is tier 1–2 and goes to the inbox.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-beyond-exam.md | #10, #6 | exam families for research, design, releases (npm, cargo, gem beside Python), data backfills, infra beyond CI, ops (3); child-authored beyond and package scenarios (3); the first graded #10 line on the train split (3) | — |
| 2 | mission-beyond-route.md | #10, #2, #8 | the deliverable kind read at intake from the files, manifests and request, its proof put on the brief as a criterion (3); finish refuses a missing proof of that kind instead of the rollup counting it later (3) | 1 |
| 3 | mission-beyond-initiative.md | #10, #1 | non-code findings ranked beside code ones, each with a red run: an infra file its validator fails, a release out of step (manifest, tag, CHANGELOG), a migration with no down, a runbook step that no longer runs, a docs claim that fails (3) | 1 |
| 4 | mission-beyond-operate.md | #10, #11 | the incident ritual opened by a red signal on its own (CI on main, a health check, a failing unit), the cause found in a throwaway copy, each runbook step proven or labelled unproven (4); fm release for any project, its push queued as a grant (3) | 1, 2 |
| 5 | mission-beyond-research-data.md | #10, #6 | an offline research exam (a local corpus holding a stale and a contradicting source) and research claims checked at finish (3); a data claim in a reply backed by the query that produced it (3) | 1, 2 |
| 6 | mission-beyond-design.md | #10, #6 | design proof from the rendered page, not the source text: computed contrast, overflow, cut text, empty grid slots, DESIGN.md token use, across sizes and themes (3) | 1 |
| 7 | mission-beyond-genesis.md | #13, #10 | fm genesis on a project with little or no code (a docs site, an infra repo, a dataset, a research question): that project kind's own §2 and held-out exam (4) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **beyond-exam.** louhi.py (BEYOND, PACKAGE, _beyond) and the scorecard row above. Before its briefs it files this
   tower's gap-map.md (gen-0 §1: one fm-recon pass per #10 area, starting from "What this generation is for") and
   coverage.md (row 10 first: all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that exists today).
   New families render offline: the research family reads a local fixture corpus, never the web (gen-0 §5); the
   release family builds and installs with no network, as relproof.py does. The scenarios that grade come from fm exam
   gen --author child (a tool-less child that never sees the code or the Missions); its own templates are a free
   fixture only. Session path: fm exam scorecard, which the next Seed and fm next read.
2. **beyond-route.** core.PROOF_KINDS and its _need_* rows (today read only after the close) and intake (sampo intake,
   sampo task new). The kind comes from ecosystem signals (manifests, file types, the validator infra.py would pick,
   dbt_project.yml) and the request, not from a keyword list (standing intent 5). Session path: intake and fm task finish.
3. **beyond-initiative.** find.py (code defects today), the validators in infra.py, docs.py, migrate.py, relproof.py.
   Each finding carries a red run as its proof (gen-0 §2 #1). Session path: fm find --rank at the start of a session in
   an unfamiliar repo.
4. **beyond-operate.** incident.py (0 incident events in 14 projects), ci.py and watch.py for the triggers, and
   release.py's Sampo-only check. A trigger that installs a timer or a unit is queued for one yes (gen-0 §2 #11); a push
   or publish leaves the machine, so it goes into the final report as a grant. Session path: the drive and fm next (an
   open incident first).
5. **beyond-research-data.** research.py, core._need_research, core.PROOF_CLAIMS (perf, docs, migration, ui and release;
   no research or data claim kind) and dataproof.py. Session path: the reply's claim check and fm task finish.
6. **beyond-design.** design.py (its ponytail note names a headless browser as the upgrade), fm shot, and the user's UI
   self-QA correction (T-3755: empty grid slots, cut text, dead space, overlap, every size and theme). Session path: fm
   task finish on a task that touched UI files.
7. **beyond-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, which lists Genesis as a feature with no exam
   kind yet. Its exam: held-out generated projects with little code and planted non-code gaps, which the tower fm
   genesis runs there has to close. Session path: fm genesis draft from a one-line or empty request.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: materials and structures. Borrow a mechanism from it that no harness has (fatigue curves, load
  paths, non-destructive testing, crack growth) and say what it becomes for non-code work. One candidate to weigh, not
  a pick: each runbook, README, infra file and data contract gets a fatigue model from its proof history and the churn
  of what it describes, and Sampo re-proves it before the predicted failure.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with the choice and why; tier 3–4 at least
  70% of what it builds, each tier backed by the gap it closes; an fm intake block with one '## Grounding' bullet per
  brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to its area plus inversion, sci-fi (the 2030 version worked back to a slice buildable today), self-modification and
  ≥ 2 lenses of its own, defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two
  credible designs → fm lane race; red-first tests; fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at fm data and fm release-check (not run in 14 days), ops playbook
  text incident.py now carries out, and design lint rules a rendered check makes redundant; each goes only with
  evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam families every other Mission is graded on. Then 2. Then 3, 6,
7 and 8 in parallel lanes up to fm lane max, and 4 and 5 once 2 is merged (the user's steer of 2026-10-31: independent
Missions run in parallel lanes, merged in table order). After each Mission, its critique (gen-1/critique-<name>.md:
scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs plain on held-out), coverage cells
filled, not-yet items added or retried, what failed, what the next Seed should change). After all: selection, the drift
check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core → a candidate built in a worktree, fm ask ID core queued for the end, counted as
  waiting on the user, not closed.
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
