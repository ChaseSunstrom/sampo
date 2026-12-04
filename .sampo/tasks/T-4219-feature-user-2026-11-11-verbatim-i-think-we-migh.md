---
id: T-4219
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-4220, T-4221, T-4222, T-4223, T-4224]
source: user
created: 2026-11-11T09:47:23Z
updated: 2026-12-03T12:47:51Z
batched_in: T-6655
---
# FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks,…
## Raw request
> FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks, XL, Huge, Giant, that allow you to do a shit ton more in one turn, instead of having to constantly iterate and whatever, and able to take one bigger things at once and actually fully plan them out and such'
## Interpretation
Reading 1 (taken): three tiers above L for work that is one thing to the user but many tasks to Sampo. A big task is planned once, in full (design, the whole breakdown into child tasks with their criteria and order, the proof on the real surface), then run as one unit: every ready child goes to a lane at once, children land on the big task's own branch, and the turn does not end or report between children; it ends when the parent's criteria pass or something only the user can give is needed. Reading 2 (ruled out): the same S/M/L loop with bigger limits for one agent: a single context doing 3,000 lines is where quality and cost go wrong, and today's L already 'stays in the main thread' and stalls there.
Evidence (this night): T-4188 and T-4185 were captured as L; builders may not take an L, so the main thread split T-4188 by hand into three M tasks (T-4200..T-4202), wrote three plans, briefed three builders one after another, accepted each, and each landed in its own train with its own full gate run and ship (the land ran 90+ minutes for six lanes); every step between was a turn that ended in a status line. The user's words: 'constantly iterate', 'take one bigger thing at once and actually fully plan them out'.
Sizes (by the breakdown, not by a guess of lines): XL = one design, 3 to 8 children, one wave or two. Huge = several subsystems, 9 to 25 children in phases, each phase ends in an integration check. Giant = a programme: milestones, each an XL or Huge of its own, re-planned at every milestone from what actually landed.
A complete version has:
- Tiers: XL, HUGE, GIANT accepted wherever a tier is (one TIERS constant in core, replacing the ("S","M","L") literals in cli, lanes, serve, bench, triggers); intake words ('huge', 'giant', 'XL:') and the unsure-goes-one-up rule extended; an L whose plan lists more than 2 child-sized parts is told to become an XL.
- A full plan before anything runs (the plan gate for big tiers): Design (what is built, the interfaces between the parts, data and state, what must not change), Breakdown (every child: title, type, S or M, files it owns, criteria with verify commands, depends on), Integration (the parent's own criteria: checks that only pass when the parts work together, and the proof on the real surface), Risks with the cheapest probe for each, and for Huge/Giant the phases or milestones. The gate checks structure, not prose: every parent criterion is covered by at least one child or by Integration; no child above M; no cycle; no two children own the same file in the same wave (else ordered); each child has a criterion that can fail.
- `sampo big plan ID` writes that plan with a planner pass (the session's own model for the design; a rival read as for L plans), `sampo big expand ID` turns the Breakdown into child tasks (reusing task split's child machinery: parent link, depends_on, inherited CONTEXT/MUST/NEVER), idempotent.
- One unit of execution: `sampo big run ID` (and the drive, when a big task is in focus): an integration branch for the parent; `sampo next` returns every ready child's lane launch at once (a wave), not one; children land on the integration branch through the train (one gate run per wave, affected tests only; the full gates and the ship run once, when the parent closes); a failed or parked child is retried or re-planned without stopping its siblings; the parent closes when its Integration criteria pass on the integration branch, then lands on the build branch as one merge with one changelog entry and its children listed.
- One turn: while a big task has ready or running children the Stop hook continues the session (the existing drive), with no report between children; the reply at the end is one report for the whole task. Standard autonomy asks once, for the plan; full autonomy self-approves after the rival read.
- Children go to the cheapest builder that can (local models first for S once they finish tasks, haiku/sonnet per the routing table); the parent's design and each wave's review stay with the main thread: one review per wave (the wave's combined diff), not one per child.
- Seen as one thing: `sampo big status ID` (the tree: done, running, ready, blocked, per wave or phase; cost and time so far against the estimate made at plan time), the status line and the Board show the parent with n of m children; concerns link to the parent.
- Giant only: milestones are planned in outline; each milestone's Breakdown is written when it starts, from the code as it then is; a re-plan note says what changed and why.
- Any project; no tier is required: S, M and L behave exactly as today.
## Assumptions (confidence)
## Acceptance criteria
- [ ] XL, HUGE and GIANT are accepted wherever a tier is, and S, M and L behave as before — verify with `python3 plugin/tests/run.py test_big_tiers -k tiers`
- [ ] a big task cannot start until its plan covers every parent criterion with a child or an integration check, with no child above M, no cycle and no shared file in one wave — verify with `python3 plugin/tests/run.py test_big_plan -k gate`
- [ ] expand makes the children with their links, order and criteria, and a second run makes none — verify with `python3 plugin/tests/run.py test_big_plan -k expand`
- [ ] every ready child is launched in one wave, children land on the integration branch, and the parent lands once when its integration criteria pass — verify with `python3 plugin/tests/run.py test_big_run -k wave`
- [ ] while children are ready or running the session is continued and reports once at the end — verify with `python3 plugin/tests/run.py test_big_run -k turn`
## Non-goals
## Approach (options → choice → why)
1) Big tiers as parent tasks with a checked full plan, child tasks, an integration branch, wave launches and one close; fails if: children conflict on the integration branch, so file ownership per wave is in the plan gate and the wave lands through the train's bisecting gate.
2) Raise L's limits and let one agent work longer; fails if: one context holds the whole change; this is what stalls today.
3) use what exists: sampo task split (children with parent links), depends_on and core.order_queue, sampo batch (one task from related items), lane brief/accept/train/land, the drive's Stop-hook continuation, the plan gate's section checks, sampo mission and mandate (pillars and standing asks), the rival read for L plans, lanes' model routing; likely outcome: choice 1 is mostly wiring: a tier constant, a plan gate, a wave launcher over lane brief, an integration-branch option on the train, and the parent's close.
4) do less: only the three tier names with bigger audit lists; fails if: nothing about how the work is done changes.
Choice: 1 on 3 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] part A: one TIERS constant and the three tiers through intake, task new/set, gates (required audits, plan depth), routing (a big tier never goes to one builder), docs; S/M/L unchanged  <- CURRENT
2. [ ] part B: the big plan gate (structure checks) and sampo big plan / big expand (children from the Breakdown, idempotent)
3. [ ] part C: the integration branch, wave launch in sampo next and the drive, waves landing through the train with affected tests, the parent's close and single land
4. [ ] part D: one turn and one report (Stop-hook continuation while children are ready or running), sampo big status, status line and Board, the estimate against actuals; Giant's milestones and re-plan
5. [ ] prove it on a real task: run T-4185 (predict the next steer) as the first XL from plan to land, and write down turns, wall time and cost against T-4188's hand-split run
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T09:47:23Z created
- 2026-11-11T09:48:02Z planned: it has criteria and steps
- 2026-11-11T09:52:05Z set depends_on=['T-4220', 'T-4221', 'T-4222', 'T-4223', 'T-4224']
- 2026-11-26T01:50:08Z batched into T-6655
- 2026-12-03T12:47:51Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
