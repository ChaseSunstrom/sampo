# Seed — generation 1 (tower aspect-4-goal-to-finish)

Parent: this tower's gen-0.md. Read it first; this Seed never overrides a MUST or NEVER there. This tower's aspect is
gen-0 §2 #4, **Goal to finish**: "Turn a vague goal into a complete plan: what a finished, best-in-class version
contains, decomposed and ordered. It carries the plan over days, across crashes and compactions, and knows when it's
actually done rather than merely stopped." Its generations work #4's gaps first.

Inputs. This tower has no gap map, coverage, not-yet or exam line of its own yet. So it reads the root tower's
(research/genesis): gap-map.md §4, gen-4/gap-map.md §4, gen-1 to gen-4's critique-*finish*.md, not-yet.md,
coverage.md row "4. Goal to finish" and research/long-false-done.md (T-2556). The live readings below were taken
while this Seed was written (2026-11-07).

## Where #4 stands (the baseline this generation beats)
- **The run's own goal can't say what is left.** `sampo goal verdict` on this project reads "stopped: the goal has no
  items; clause unaccounted: Genesis: build Foreman into a self-directing harness per research/genesis/gen-0…".
  T-2913 taught `goal plan` to read the cited document (`mandate.doc_items`, mandate.py:516), so it lists 13
  capabilities and 3 DONE-WHEN clauses. But `goal plan --apply` never ran on the live mandate, and no capability
  item links to a task or an exam row. If it were applied today, the verdict would list 13 unmet items and give no
  way to close any of them (gen-4/critique-goal-to-finish.md).
- **False done is the user's first complaint** (gen-4 review #1 and #20). On the long tier the foreman arm finished
  0 of 6 goals and claimed done falsely on all 6; plain finished 1 of 6 and claimed done falsely on 5. T-3057 (find
  each run's cause, fix it test-first, rerun) is planned and not started. T-3076 was dropped as its duplicate. Of
  the 31 failed checks over 12 goals, research/long-false-done.md files 17 as "out of the goal's reach" (the hidden
  key demands an interface the goal never states), 9 as "planned but not built" and 5 as "built but different".
- **The done gate reads an old verdict.** `hooks._goal_gate` (hooks.py:4686, T-2137) holds a done claim only when
  `mandate.fresh_verdict` (mandate.py:718) has a *stored* verdict under a day old that says stopped. With no stored
  verdict, or one written before the tree changed, a done claim passes unchecked. That fits a session in a fresh
  exam project.
- **No #4 exam result.** `sampo exam scorecard` row 4 reads "too few (vague, goal): no graded vague, goal scenarios
  yet". This tower has 0 exam lines.
- **Carry-over exists but no test has stressed it.** The PreCompact checkpoint with `sampo resume`, the SessionStart
  goal line (hooks.py:679, T-2139) and the Stop drive are all built. The long tier's planted kill, pause and
  compaction faults (T-2262) report "resumes needed 0". Inside builder lanes, `sampo lease take` and the evidence
  calls exited 1 and drew 7 isolation refusals (friction 2026-11-04, gen-4 mission-goal-to-finish.md).
- **Surfaces.** The root coverage row for #4 has 6 cells. Its F: paths name pre-rename files (plugin/lib/fmhooks.py,
  fmcore.py, fmmcp.py, fmcode.py, fmagents.py) that are now plugin/lib/sampo/*.py. It also records that Gemini and
  opencode have no Stop done gate.

## What this generation is for
After this generation, a goal Foreman holds, starting with this run's own Genesis mandate, must **compute** its own
done and name what is left, and a session must not be able to **claim** done past it. A Mission that only improves a
listing, a report or a plan's text is tier 1–2 and goes to the inbox. Each Mission's criteria are written on the
verdict, the gate or an exam line on this project, never on a plan's output (the gen-4 critique's lesson: a green
plan is not a working goal).

#13 runs this tower (Kalevala drives it). Gen-0 §3 puts #13 in generation 1, and #13's part here is that the Genesis
run's own goal knows when it is done, which is Mission 2. It is listed as Mission 2's second capability and not
built twice.

## Selection rule for this generation
The largest open #4 gaps come first, at tier 3–4, with dependencies honoured and at most 8 Missions. The exam comes
first, because every later criterion and the selection are graded by it. The live ledger is second, because the done
gate and every later Mission read its verdict. Work another tower owns is linked, not rebuilt: before intake, each
Mission searches `sampo queue` and its open tasks for the same gap, and takes over an existing task by naming it on
its Task: line (T-3057 belongs to Mission 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-goal-exam.md | #4 exam, #6 | graded vague and goal scenarios with hidden contents keys and a held-out third (3); a done-claim grade: true done vs false done per scenario (4); the six long false dones as a free regression corpus graded on kept trees (3); the reach class tagged as the exam's own key defect (3) | — |
| 2 | mission-goal-ledger.md | #4, #13 | goal ledger applied to the live mandate, verdict before and after (4); each capability item linked to its exam scorecard row or task (4); planner proposals naming non-existent verbs or the old fm name dropped (3); this tower's gap-map.md, gen-0 §1 (3) | 1 |
| 3 | mission-done-gate.md | #4, #6 | done computed, not claimed: a done claim with no verdict or a stale one is held until the verdict reruns (4); T-3057's per-run causes fixed test-first (4); each Done-when line and each stated requirement checked on the final tree before done (3) | 1, 2 |
| 4 | mission-contents-plan.md | #4, #2 | vague goal to a grounded contents list in an unseen repo, each item with a check that is red today (3); ordered by dependency and value (3); recall and false items scored against the vague keys (3) | 1 |
| 5 | mission-carry-over.md | #4, #9 | a free fault replay: kill, compaction, usage-limit pause and a new day mid-goal resume the same goal and next item with no item lost (3); a goal carried into builder lanes without isolation refusals (3); a goal that lapses unfinished reads stopped, never done (3) | 2 |
| 6 | mission-goal-surfaces.md | #4 | this tower's coverage.md row for #4, every stage × surface cell grounded in current files (3); a done gate on agents with no Stop hook (3); the verdict on the pane, the MCP goal tool and the site (3) | 2, 3 |
| 7 | mission-done-learning.md | #4, #7 | each false done found later (a reopen, a revert or re-fix within 30 days from `sampo outcomes`, a user correction) becomes a new done check class automatically (3); a goal's done quality scored on outcomes it didn't author (3) | 3 |
| 8 | mission-moonshot.md | moonshot (no §2 capability) | this tower's moonshot catalogue started toward the mix, wild bar met for extreme and massive (4); the cheapest kill test for each extreme or massive (4); one advanced a stage (4) | — |


## Mission notes (what each one must not miss)
1. **goal-exam.** `sampo exam gen` renders the vague and goal kinds, at least 9 each, with a held-out third that is
   never shown to a Mission or used for selection. The outside third is authored by a tool-less child
   (`--author child`). A vague key is a contents list: what a finished, best-in-class version holds, each entry with
   a hidden check. The done-claim grade reads the session's last claim against the hidden checks, so a false done
   costs more than an unfinished goal that says it stopped. The six long false dones are replayed by rerunning the
   hidden checks on the kept trees, which needs no session and so fits the testing cadence. If the trees are gone,
   `sampo exam long gen` regenerates the goals, and the session arms wait for the end-of-run exam. The 17
   reach-class checks are tagged as key defects for the final report. A Mission never rewrites an exam key so that
   Foreman passes.
2. **goal-ledger.** The first step files this tower's gap-map.md (gen-0 §1): what #4 has, what is partial and what is
   missing, each with file and verb evidence, from a fresh read of mandate.py, hooks.py's Stop gates, exam long and
   the resume path. Then `goal plan --apply` runs on the live mandate. It only adds items (mandate.cmd_plan); the
   goal before it goes into the task log (`sampo goal show --json`) so it can be restored, and the choice is recorded
   with `sampo decide`. The `--done-when` floor every unlinked item gets must fail until the item is linked (never
   `true`), or the ledger itself becomes a false done. Each capability item links to its scorecard
   row's check or its tasks (`sampo goal link`, `--done-when`). The criterion reads "on this project
   `sampo goal verdict` names N unmet items", with today's N in the log before and after. The planner's model
   proposals pass `mandate._grounded` (mandate.py:420) or are dropped, and every proposal naming a verb `sampo which`
   doesn't know is dropped too. Every Kalevala tower's own gen-0 DONE-WHEN gets the same ledger, so
   `sampo genesis --tower NAME status` prints its verdict. Root not-yet item "Byte-stable goal card in the cached
   prefix" is retried here only if the applied goal card passes 2k tokens; otherwise the Mission records "blocker
   holds" with the measured size.
3. **done-gate.** T-3057's research note comes first: one named cause per false-done run. The gate change keeps the
   Stop hook's cost flat. It reads meta only (the stored verdict's tree against HEAD). When the stored verdict is
   missing or stale, a done claim is held with "run sampo goal verdict", once per cause set, and counts toward
   DRIVE_MAX. Checks never run inside the hook. The red-first test is one run's shape from
   research/long-false-done.md. The end-of-run reading is the long tier: the foreman arm's false-done count falls
   below plain's on the same goals.
4. **contents-plan.** Ideas must come from the project and from ecosystem tools (standing intent 5: general, not
   hand-written checklists per project kind). Approaches to weigh, at least: a model-drafted list kept only where
   grounded; the project's own signals (`sampo find --rank`, its tests, docs and CI) as the list; the user's finished
   goals as precedent; and do less, which grounds and orders the items `plan` already proposes. Each kept item gets a
   check that `mandate.red_before` (mandate.py:309) proves red on today's tree. An item with no red check is labelled
   unproven, never counted as met.
5. **carry-over.** The replay is scripted and free: a goal's journal is cut at a kill, a forced compaction, a usage
   pause and a day change, then `sampo resume` and the SessionStart line are read back against the ledger. The
   Mission checks what `mandate.lapse_finding` (mandate.py:63) does with an unfinished goal on its end day; the live
   mandate stands until 2026-11-12. The worktree parity check covers every verb the goal path calls inside a builder
   lane.
6. **goal-surfaces.** The coverage row is written against plugin/lib/sampo/*.py with real paths, and `sampo genesis
   check` holds it. For agents without a Stop hook (Gemini, opencode; see agents.py), the done gate moves to the
   step that agent does have. The site page shows the ledger's real items and verdict; the pane and statusline read
   `mandate.fresh_verdict`, not a new reader.
7. **done-learning.** The input is outcome survival from `sampo outcomes` and the user's corrections, which are
   signals Foreman didn't author (the standing rule from 2026-10-30). The output is a new check class in the
   done gate, behind a registered trial with the metric it should move: false done per closed goal.
8. **moonshot.** It gets its own section below.

## Moonshot (one Mission a generation, from gen 2)

This tower runs it from gen 1, because the 2026-11-02 steer advances the campaign (MOONSHOT.md part A) in every
generation. Moonshot ideas fit no coverage.md cell and no gen-0 §2 capability, and they are judged only on novelty
and value (the 2026-10-31 rule). This tower starts from its own aspect: what "finished" could mean that no harness
has.
- Far-domain lens: control theory. Borrow a mechanism from control theory that no harness has, and say what it
  becomes in Sampo.
- Campaign (MOONSHOT.md part A, advanced in every generation): each tower keeps its own catalogue in its home
  (`moons._home` is `rune.home`, so `--tower` rate and order work on this tower's moonshot.md). This tower's starts
  at 0 of 100, toward a mix of low 5, medium 10, high 15, xhigh 20, extreme 25 and massive 25. Two things stay shared
  at the root and are not copied here: the root's own campaign (20 of 100) and the moons store (`sampo moons`), which
  is the bulk source this Mission draws candidates from. An idea already in the root catalogue isn't filed again.
  Each idea is a '### M-NN · title' block with Tier, Domain, Lens, Prior art, Better by, Novelty, Needs, Unblocks,
  Kill and Stage lines. Then `sampo genesis --tower aspect-4-goal-to-finish moonshot rate` tiers the unrated ones,
  blind to the author's tier; a tier typed into the file counts for nothing.
- Wild (T-2858, the user's 2026-11-03 steer "I want wild"): an extreme or massive moonshot must make people who build
  agent harnesses ask "is that even possible?", with the reviewer's wild score at 4 or above, or it counts as xhigh.
  Pricing, auctions, escrow, warranties, bets and bands are tools inside a moon, never the moon. The big ones also
  use one generator per wild lens: living software, physics and time, civilization scale, 2040 worked back, the
  impossible list, and mind and senses. Name the one part no existing machinery does, and put it at the centre of
  What and of Kill.
- Kill tests: every extreme and massive moonshot gets the cheapest experiment that could prove it wrong, written as
  'Kill: <experiment> → viable' with its Needs, or '→ not-yet: <blocker>'. Nothing is killed for ambition.
- Floor: advance at least one extreme or massive moonshot by a stage (idea → kill → slice → full), and write
  'Advanced: M-NN <stage> (T-NNNN)' in gen-1/mission-moonshot.md. Every built moonshot carries a Measure: line.
- Frontier: there is no digest before gen 2 (`fm genesis frontier` starts there). Outside material comes only in gen-0
  §5's targeted form.
- Steer expansion (MOONSHOT.md part B): `sampo exam steer` held out 22% of the reference clauses over 13 cases
  (steer-20261102T212604-3954). Mission 4 reads it, because expanding a vague goal into its contents is the same act
  as expanding a steer. Every correction of an expansion becomes a new case.

## Every Mission carries these (do not restate gen-0; point to it)
- **Shape**: the capability spec (gen-0 §2 #4, plus any second capability in its row), the gaps it closes, the
  coverage cells it fills, the exam kinds it adds and how each is graded, the long-horizon goal it is decided on at
  the end of the run, 3+ approaches with the choice and why, a tier 3–4 share of at least 70% (gen-0 §3; the critique
  re-tiers any label it can't back with the gap it closes), an `fm intake` block with one `## Grounding` bullet per
  brief that names the code, and done-when.
- **Process**: `fm mission`, then `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6`. Lenses are
  fitted to #4, plus inversion (how a goal gets falsely closed, abandoned or gamed), sci-fi (the 2030 version, worked
  back to a slice buildable today) and self-modification, plus at least 2 invented lenses defined in the pack. Tier 4
  or uncertain work starts as `fm lane new ID --spike`; two credible designs go to `fm lane race`. Tests are red
  first, and each task closes with `sampo task finish` and its audits. Testing cadence: zero-token arms (finders,
  oracle, empty) on all scenarios, and at most a Haiku smoke run of foreman vs plain on 9 or fewer held-out ones. The
  smoke run never decides done, selection or a lean change. The long tier waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Hook p95, rules size and injected context may not grow. No new verb where
  `sampo goal` covers it, and a replaced path is removed in the same task.
- **Retry**: a step that fails with two genuinely different approaches → `sampo decide` the diagnosis, the idea goes
  to this tower's not-yet.md with its blocker, the task is blocked (not dropped), and work moves on. A part that needs
  protected core gets a candidate built in a worktree and queued for the user. Its scenario counts as "waiting on the
  user", not closed.
- **gen-0's MUSTs and NEVERs, verbatim** (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Standing intent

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

The user's steers recorded since gen-0 bind this tower unchanged. They live at the root (the latest root seed's
"The user's standing rules (steers)" and `sampo decide`). From gen 2 on, this tower's seeds carry them whole.

## Order of work
1 → 2 → 3, then 4–8 in that order, one at a time. An L brief stays in the main thread, and its open S/M briefs run in
parallel lanes, merged in Mission order. After each Mission comes its critique, gen-1/critique-<name>.md, which
covers: the verdict, gate and exam lines closed vs planned; outside signals (`sampo outcomes`, a cold `fm second`
read, foreman vs plain on held-out scenarios); coverage cells filled; not-yet items added or retried; what failed;
and what the next Seed should change. After all eight come selection (provisional until the end-of-run exam), the
drift check against gen-0, and the completeness sweep (gen-0 §7). The sweep also requires this tower's live
`sampo goal verdict` to name its open items, not "the goal has no items". Then the gen-2 Seed is written by
`fm genesis` itself.

## Done for this generation
The live Genesis goal's verdict names its unmet capability items, each linked to a check. A done claim against a
missing or stale verdict is held. The #4 row of `sampo exam scorecard` has graded vague and goal scenarios with a
held-out third. The six long false dones are a regression corpus that the zero-token grader runs. One extreme or
massive moonshot has advanced a stage. Every Mission has a critique.
