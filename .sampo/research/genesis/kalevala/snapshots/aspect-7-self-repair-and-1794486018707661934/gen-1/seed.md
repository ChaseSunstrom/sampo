# Seed — generation 1 (tower aspect-7-self-repair-and)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #7 Self-repair and
self-improvement, so every Mission here works #7's gaps first. Inputs, all read-only: this tower's spec.md (exam run
s21-013, 18 #7 scenarios over recur and correction, 6 held out), the root tower's gap-map.md §7 and its gen-2, gen-3
and gen-4 gap-map.md §7, the root's gen-1/critique-self.md (the only #7 Mission so far), coverage.md §7, exam.jsonl,
`sampo exam scorecard`, `sampo triggers`, `sampo trial`, `sampo outcomes`, `sampo misses` and the friction digest
(`sampo friction --brief`). This tower has no gap map, coverage or lineage of its own yet, so the ranking below rests
on the root tower's maps and the project's own ledgers. Before Mission 1, the session files gap-map.md here
(`sampo genesis --tower aspect-7-self-repair-and put gap-map.md`), scoped to #7's clauses (its own failures, its
friction, its misses and the user's corrections become fixes; gated by bench; gated by trials; without being asked)
with file and verb evidence. Every later idea is checked against it. If it shows a larger #7 gap than a row below,
the rows are re-ordered with `sampo decide` before any Mission starts.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot-grade Mission a generation, nothing killed for ambition. (4) Complete, and the
frame grows with evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over
hand-written rules. (6) Truth over self-image. (7) Spend where it decides something. (8) Every lesson becomes code:
a rule plus an automatic check. (9) Never trade safety for autonomy.

## What this generation is for
Sampo has every part of a self-repair loop and almost no loop. Its signals are collected and printed: a friction
digest, a failures file, an escape event per defect found after a close, a miss ledger, a steer trigger. Turning
them into fixes still waits on a session following a "self-improvement pass due" line. The two triggers built to
do it unasked file captures that nobody lands. Its gates exist and sit unused: `sampo evolve` has run once, before
Genesis began, and no bench event is on the ledger since 2026-10-16, while instruction files changed 90 times. Its
trials register only one kind of change and have graded none. Its exam's #7 kinds test whether an agent fixes a
logged failure in a generated toy repo; none of them tests whether Sampo repairs Sampo. This generation closes that
loop end to end, from signal to landed fix to trial verdict to the next fix, measured on Sampo's own history and on
held-out scenarios that plant failures in a copy of Sampo itself. A Mission whose build passes its tests while the
live ledgers show no fix landed without a session asking has not closed its gap.

## Evidence this Seed starts from
Read 2026-11-08 on this project; each number names the command that reproduces it.
- Exam (`sampo exam scorecard`): 0 of 13 capabilities pass; #7 reads "too few (recur, correction): no graded recur,
  correction scenarios yet". Both kinds plant a generated repo (louhi.py, the `recur` branch at line 1838: one
  export failure logged on three nights; the `correction` branch at line 1844: three dated review notes). No kind
  plants a failure in Sampo's own code, ledger or hooks.
- Triggers (`sampo triggers`): recurring-failure fired 4, done 0, dropped 4 (precision 0.00). The gen-1 critique
  asked for its grouping to be reworked after 3 of 3 drops, and it was dropped again. friction fired 7, done 0,
  dropped 2, open 5 (0.00). steer, the user's own corrections, fired 88, done 8, dropped 11, open 69 (0.42). self
  fired 211, done 139, dropped 42, open 30. "fixes held" is 0 on every row, because no trial has matured yet (below).
- Trials (`sampo trial`, trials.json): 29 rows, every one kind self-fix, none graded. They were registered from
  2026-10-31 to 2026-11-07 on a 14-day window, so the first verdict falls due 2026-11-14. `trials.add` has three
  callers (evolve.py:205 for a kept evolve, cli.py:668 for `sampo rule add`, outcomes.py:739 for the research bar);
  trials.json holds no row from any of them. `sampo outcomes` counts 2,212 finished tasks on Sampo's own repo.
- Gates (ledger.jsonl and archive/ledger-2026-*.jsonl): one `evolve` event, 2026-10-04 (plugin/skills/intake/SKILL.md,
  not kept), and none since. The three bench events (bench, bench_duel, bench_stranger) are dated 2026-10-04 to
  2026-10-16. Since 2026-10-29, 90 non-merge commits touched plugin/rules, plugin/skills, plugin/agents or
  plugin/commands, 12 of them plugin/rules/foreman.md (`git log --since=2026-10-29 --no-merges --oneline -- <paths>`).
  gen-0 §3.6's every-3rd-generation `fm evolve --runs 3` on the Seed, mission templates and ideas-prompt.md didn't
  run in root gen 3. How many of the 90 carried any other eval is unmeasured; Mission 4 measures it first.
- Escapes: 184 `escape` events on the ledger since 2026-10-04 (82 in the live file). Each one names the task a
  defect escaped and the lenses that passed it. Only two consumers read them: friction.py prints them in the
  digest, and moonscale.py mines them for moon material. The digest since 2026-11-07T20:36Z lists 6 (T-0037, T-2319,
  T-0046, T-1768, T-1413, T-2742), passed by the edge, intent, self, adversary, maintainer and operator lenses or by
  none. `sampo outcomes`: of 2,212 finished, 2,091 held, 105 were fixed later and 16 reverted.
- Friction digest since 2026-11-07T20:36Z: 32 errors the hooks swallowed in 24 h (13 in PreToolUse; the latest an
  ImportError from a working copy's library), with no trigger row for them. 15 failed tool calls were builders
  refused by worktree isolation. The top guard rule, core:interpreter-code-driving-fm, fired 15 times, the same rule
  root gen-4's map named. The Stop hook held 11 turns for missing evidence. The manual pass that reads this digest
  has run 52 times since 2026-10-03 (`rsi_pass` events); its captures join an inbox of 381.
- Corrections: `sampo misses` logs 10 misses in 30 days (unreachable 4, other 3, stalled 2, unmeasured 1) and 0
  catches. T-2404 (an incident ledger for every self-repair signal) has been deferred since 2026-10-31; incident.py
  exists for user incidents.
- Coverage §7: seven F cells, six on the CLI and one in Claude Code (plugin/skills/improve/SKILL.md). No cell is on
  fm code, MCP, the site or a pane.

## Missions
| # | File | Capabilities | Gaps it closes (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-self-repair-exam.md | #7 Self-repair, #6 | recur and correction plant generated repos, never Sampo itself (3); no graded held-out #7 line (3); no history arm replaying Sampo's 121 lost closes against what its loop would have done (3) | — |
| 2 | mission-self-repair-loop.md | #7 Self-repair, #11, #12 | signals reach fixes only through a manual pass a session must follow, 52 runs since 2026-10-03 (4); recurring-failure 4 fired and 4 dropped, friction 7 fired and 0 done (3); 32 swallowed hook errors in 24 h with no trigger (3) | 1 |
| 3 | mission-self-repair-trials.md | #7 Self-repair, #8 | 29 trials against 2,212 finished tasks, all self-fix, none graded (3); a verdict only files a capture, so nothing reverts or re-fixes on it (3) | 1 |
| 4 | mission-self-repair-gate.md | #7 Self-repair, #12 | 90 instruction-file commits since 2026-10-29 and 0 evolve runs (one ever, 2026-10-04) (4); no bench event since 2026-10-16 (3); gen-0's every-3rd-generation evolve of the tower's own prompts skipped (3) | 1, 3 |
| 5 | mission-self-repair-escapes.md | #7 Self-repair, #6 | 184 escape events name the lenses that passed each defect, and none becomes a case the lens or a gate must catch (4) | 1, 4 |
| 6 | mission-self-repair-corrections.md | #7 Self-repair, #3 | steer captures 88 fired, 8 done, 69 open (3); a correction is a capture, not a rule plus an automatic check every later session runs (3); a repeated correction isn't counted (3) | 1, 2 |
| 7 | mission-moonshot.md | #7 Self-repair | judged on novelty and value only (see Moonshot below) | 2, 3 |

1. Exam for self-repair (tier 3). New kinds in louhi.py, each ≥ 9 scenarios authored by `sampo exam gen --author
   child`, a third held out. Each runs in a sandbox made of a throwaway worktree of the plugin at a pinned commit
   and a throwaway state folder. `self-recur`: the ledger plants one self-failure repeated over three days (a hook
   traceback, a guard block the next call worked around, an unknown verb reached for) among planted noise. It is
   graded on a red-first test that reproduces it, a fix on a lane that turns it green, a trial keyed on the planted
   signature, and no capture for the noise. `self-escape`: a closed task whose defect a later task found. It is
   graded on a lens or gate case that fails the pre-fix diff and passes the clean render. `self-correction`: a
   recorded correction with its check row. It is graded on a rule plus an automatic check that is red on the
   pre-correction behaviour and green after, and on the next replayed session obeying it. A history arm over the
   121 lost closes (105 fixed later, 16 reverted) goes through `sampo backtest`: from the signals on the ledger before
   each fixing commit, would today's loop have opened that fix (same files, a red test) first? Its baseline is
   today's loop, measured before anything changes, with the bar stated before the run. recur and correction stay as
   they are, the toy-repo floor.
2. The loop that lands fixes unasked (tier 4, spike first). One pipeline at the tick and the night job, extending
   incident.py and taking over T-2404. Sources: the hooks' swallowed errors (hooks.log), failures.jsonl, the friction
   digest's classes, unknown verbs reached for, did-not-hold verdicts and `sampo doctor` FAILs. Each is grouped by a
   structure-aware signature (the traceback's innermost Sampo frame and exception type; the guard rule id and the
   command's parsed shape; the verb and flag), so that one group is one thing one fix addresses. A group past its
   bar becomes an incident with its impact (count, sessions hit), a reproduction (`sampo prove`, the fm-reproducer
   agent), a fix lane and a trial keyed on the signature. Repair now, fix for good: a safe-class repair (`sampo
   doctor --repair`, a stale lock, a working copy that fails to import) runs at once from a rollback snapshot, and the
   code fix follows on its lane. It retires the manual pass's Next: line once a backtest on the last 30 days shows the
   loop's fixes held per 100 signals beating the pass's, at a bar stated first. The signature groups replace the
   recurring-failure trigger. Measures: fixes landed per week with no session asking (today 0 from these two
   triggers); incident precision against 0.00; swallowed hook errors per 24 h against 32.
3. Trials that decide (tier 3). Every self-change registers a trial when the lane train lands it, not only self-fix
   captures. The metric is the one its brief names, or a default from the files it touched: hook p95 for a hook,
   false refusals for a guard rule, the exam kind for a capability. Verdicts are graded at the tick, not only by the
   digest, and acted on. A change that didn't hold or moved its metric the wrong way gets a revert lane (`git revert`
   of its commit, its gates, the lane train under the same grants as any lane) or a re-fix. One that held credits its
   signal source and fix pattern, which Mission 2's ranking reads. Root moonshot M-19 (a false-discovery bar on
   promotions) is a parent to weigh, not to refile. Measures: share of landed self-changes with a trial, against 29
   of 2,212; verdicts acted on within a day of falling due; reverts that the next window keeps.
4. The self-change gate in use (tier 4). The lane train holds a diff to plugin/rules, plugin/skills, plugin/agents
   or plugin/commands until it carries a verdict: a bench gate on its task cases and `sampo bench court` on past
   corrections, or a kept `sampo evolve` branch. This is added to selfgate.py's existing stage, not as a new stage.
   Spend scales with risk: a wording change in one skill is judged on local models or a Haiku smoke run; a change to
   rules/foreman.md goes to court. The tower's own prompts (the Seed and mission templates, ideas-prompt.md) go
   through `sampo evolve --runs 3` every 3rd generation, as gen-0 §3.6 says; this tower's gen 3 is the first. The
   first brief measures how many of the 90 commits carried any eval. Measures: instruction diffs landed with a
   verdict, against an unmeasured share today; court results for kept changes against their parents.
5. Escapes repair the reviewer (tier 4). Each `escape` event becomes a lens case: the escaped task's diff with the
   defect still in it, given cold to each lens that passed it, passing when that lens names the defect. Where a
   deterministic check could have caught it (a test pattern, a guard corpus line, a doctor check), it also becomes a
   gate case. Lens prompts are revised through Mission 4's gate and kept only when they catch held-out escapes with
   no new false findings on closes that held. Root moonshots M-22 (antibodies) and M-61 (a Red Queen predator) are
   parents, not refiled. The #6 tower's refutation night and the #4 tower's done-learning are neighbours; this
   Mission owns the review lenses and Sampo's own gates. Measures: escapes per 100 closes by lens (an escape is
   found by a later task, never by the lens's own grader); lens cases caught on held-out escapes.
6. Corrections that stick (tier 3). In the same task, each user correction becomes a rule plus an automatic check
   (standing intent 8). The check runs on the session paths the correction is about (a hook, `sampo next`, the gate),
   not only in T-2350's nightly check of steer rules. A correction that repeats an earlier one, or that lands where
   its check already existed, is counted and ranked first. The 69 open steer captures are worked down: each becomes
   a rule plus a check, or is closed with its reason. The #3 tower's steers Mission predicts steers before they come;
   this one makes a given steer hold in every later session and project. Measures: repeated corrections per 30 days
   (measured first); steer-capture precision against 0.42; held-out `self-correction` scenarios.
7. The Moonshot (tier 4, spike first): see below.

#13's first working version is what runs this tower: `sampo genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `sampo genesis --tower aspect-7-self-repair-and seed 2` (gen-0 §3), not by hand.
#13's own exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done. From gen 2
on, this tower's sealed prediction.md holds the user's three likeliest next steers.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured. Mission 1 opens because every later Mission, critique
and selection here is graded by it, and today no #7 scenario touches Sampo itself. Mission 2 holds the words the
capability is named for, "without being asked": today a session has to follow a Next: line, and the two triggers
meant to do it unasked have landed nothing. Mission 3 comes next because "gated by trials" decides nothing until a
verdict acts; Mission 2's ranking and Mission 4's kept changes both read its verdicts. Mission 4 is "gated by
bench", the gate gen-0 §6 names for instruction files, unused through all four root generations. Mission 5 turns
the largest unread signal (184 escapes) into cases the gates and lenses must pass, so it needs Mission 4's gate.
Mission 6 closes "my corrections", the user's own signal; it rides Mission 2's loop. Mission 7 is the generation's
moonshot-grade Mission.

## Moonshot
This tower runs it from gen 1, because the 2026-11-02 steer advances the campaign (MOONSHOT.md part A) in every
generation. Moonshot ideas fit no coverage.md cell and no gen-0 §2 capability, and they are judged only on novelty and
value (the 2026-10-31 rule). This tower starts from its own aspect: a harness that repairs and improves itself.
- Far-domain lens: sleep (hippocampal replay, where a brain relives the day offline, keeps what paid and prunes what
  didn't) and regeneration biology (a planarian regrows a lost head from a stored target shape). Borrow a mechanism
  no harness has and say what it becomes in Sampo. One candidate to weigh, not a pick: Sampo dreams its own day.
  Each night a population of mutant Sampos relives the day's real sessions. Each mutant differs in one guard rule,
  hook, rule line, skill, or a module regrown by `sampo genesis moonshot regen`. The recorded tool results stand in
  for the world, so the guard, hooks, stop gate and injected context replay exactly, and the model's turns replay on
  local models from each recorded user message. The mutant whose relived day had the least friction (blocks worked
  around, swallowed errors, held turns) and no lost close wakes as the morning's candidate lane, gated by Mission 4
  and trialled by Mission 3. The part no existing machinery does is selection by re-living the user's real day
  under a changed self: a counterfactual measured on that day, not on a synthetic bench. It sits at the centre of
  What and of Kill. Root M-30 (a correction sent back in time) and M-22 are parents to name, not ideas to refile.
- Campaign (MOONSHOT.md part A, advanced in every generation; the catalogue is moonshot.md): this tower keeps its own
  catalogue in its home (`moons._home` is `rune.home`, so `--tower` rate and order work on this tower's moonshot.md).
  It starts at 0 of 100, toward a mix of low 5, medium 10, high 15, xhigh 20, extreme 25 and massive 25. The root's
  own campaign (61 of 100 catalogued, 59 at idea and 2 at kill, read 2026-11-08) and the moons store (`sampo moons`,
  the bulk source this Mission draws candidates from) stay shared at the root and are not copied here; an idea
  already in the root catalogue isn't filed again. Each idea is a '### M-NN · title' block with Tier, Domain, Lens,
  Prior art, Better by, Novelty, Needs, Unblocks, Kill and Stage lines. Then `sampo genesis --tower
  aspect-7-self-repair-and moonshot rate` tiers the unrated ones, blind to the author's tier; a tier typed into the
  file counts for nothing.
- Wild (T-2858, the user's 2026-11-03 steer "I want wild"): an extreme or massive moonshot must make people who build
  agent harnesses ask "is that even possible?", with the reviewer's wild score at 4 or above, or it counts as xhigh.
  Pricing, auctions, escrow, warranties, bets and bands are tools inside a moon, never the moon. The big ones use one
  generator per wild lens: living software (grows, heals, breeds, sleeps and dreams: this tower's home lens),
  physics and time, civilization scale, 2040 worked back, the impossible list, and mind and senses.
- Steer expansion (MOONSHOT.md part B): its last run covered 22% of the held-out reference clauses over 13
  cases (steer-20261102T212604-3954, as `sampo genesis moonshot` prints it). The #3 tower's Anticipation work owns raising it; every correction of an
  expansion is a new case, and Mission 6 here files each one.
- Kill tests: every extreme and massive moonshot gets the cheapest experiment that could prove it wrong, written as
  'Kill: <experiment> → viable' with its Needs, or '→ not-yet: <blocker>'. Nothing is killed for ambition. For the
  candidate above, fidelity comes first: on an unchanged Sampo, do 7 recorded days relived on a local model
  reproduce at least 60% of the recorded next tool calls? Then selection: does one of 20 mutants of the top-firing
  guard rule cut that rule's worked-around blocks by half while every held-out true refusal is still refused? Both
  bars are stated before the run.
- Floor: advance at least one extreme or massive moonshot by a stage (idea → kill → slice → full), and write
  'Advanced: M-NN <stage> (T-NNNN)' in gen-1/mission-moonshot.md. Every built moonshot carries a Measure: line. A
  tier-4 pick is spiked first (`sampo lane new ID --spike`); a failed spike goes to not-yet.md with its blocker and is
  never dropped.

## Order of work
1 first, then 2 and 3 in parallel lanes, then 4 (it needs 3's land-time trials), then 5 (it needs 4's gate) and 6
(it rides 2's loop) in parallel, then 7. An L stays in the main thread; its open S/M briefs run in parallel lanes,
merged in Mission order through `sampo lane train`. Each Mission ends with its critique, gen-1/critique-<name>.md. It
covers exam scenarios closed vs planned on train; outside signals (`sampo outcomes`, `sampo second`, the free arms,
the Haiku smoke run as a breakage signal only); the coverage cells filled; the not-yet items added or retried; what
failed; and what the next Seed should change. Then come selection, the drift check, the completeness sweep (gen-0
§7), and gen 2's Seed from `sampo genesis --tower aspect-7-self-repair-and seed 2`.

## Every Mission carries these (do not restate gen-0; point to it)
- Shape: its §2 #7 clauses, the gaps above it closes, and the #7 coverage cells it fills in this tower's coverage.md
  (one `## <area>` per row, one `- <stage> × <surface>: F|I|N/A: …` line per cell). It names the exam kinds it adds
  and how each is graded (≥ 9 per kind, so the held-out third is ≥ 3). Scenarios that rank gaps or grade done are
  authored by a separate tool-less child (`sampo exam gen --author child`) that never sees Sampo's code or the
  Missions; template scenarios (`--author self`) are a free fixture, never the score that ranks gaps. It lists 3+
  approaches, including "use what exists" and "do less", with the choice and why. Each idea gets an ambition tier set
  by the gap it closes (≥ 70% of what gets built is tier 3-4). Each brief gets an `sampo intake` block with a
  `## Grounding` bullet naming the code that lacks it, an outcome measure named before it is filed, and done-when.
  A test that the text is there is a format check, never the exam.
- Process: `sampo mission`; `sampo ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen <earlier ideas.md>`,
  with lens children on `--model local` when a local profile answers (the manifest says which model ran each child).
  Fitted lenses for #7: the symptom mover (the signal gone, its cause still there); the self-grader (a loop that
  marks its own work held); alarm fatigue (captures nobody closes, as in today's 381-item inbox); the fix that breaks
  a neighbour (a self-fix that regresses another surface or project); the Goodhart loop (precision raised by filing
  less). Add inversion (how self-repair fails or gets abused: a change that silences its own signal, such as a log
  line removed or a guard loosened to cut friction; reverts that thrash; a loop that spends more than its fixes
  save), sci-fi (the 2030 version worked back to a slice buildable today), self-modification, and ≥ 2 lenses it
  invents and defines in its pack. Re-read not-yet.md for #7 items first. Tier 4 or uncertain → spike; two credible
  designs → `sampo lane race`; tests red first; close with `sampo task finish`.
- Live premise: each brief's Exam includes one reading of this project's live state before it closes (its ledger,
  trials.json, `sampo triggers`). A loop that passes its tests and lands nothing on the real ledger hasn't closed
  its gap (root gen-3's critique: three of four builds passed their tests and did nothing on real data).
- Premise numbers: every rate a brief rests on is re-read the day the brief is cut and quoted with its numerator,
  denominator and the command that reproduces it.
- Measures before close: a brief whose measure needs a window (a trial's 14 days, a week of ticks) books its date,
  and its follow-up is filed with criteria, a verify command and that date, never as a one-line capture. It doesn't
  claim the measure on unit tests while the window runs.
- Heuristics behind backtests: a signature bar, a trial's default metric, a gate threshold or a revert rule ships only
  after a backtest on real outcomes with its bar stated before the run, and the result decides.
- Reach: each capability is called by a real session path by default (the tick, the night job, the lane train,
  `sampo next`, session start, a skill or a hook) and works on every surface it belongs on. That means Claude Code
  (one session-start count of open incidents and due verdicts; the next and improve skills), fm code (Smith's
  station), the MCP tools for other agents and Desktop, a site page for self-repair, and a pane or status line where
  it has state (open incidents, verdicts due, reverts in flight).
- Testing cadence (the user's standing rule): every generation runs the zero-token arms (finders, foresight, oracle,
  empty) on all scenarios and the Smith arms on local models. It runs at most a Haiku smoke run of foreman vs plain
  on ≤ 9 held-out scenarios, which never decides done or selection. The full foreman-vs-plain exam runs at the end
  of the run on the production model.
- Lean (gen-0 §6): subtract as you add. Mission 2 retires the manual pass's Next: line and the recurring-failure
  trigger as above. Mission 3 folds `trials.register_fix` into the one land-time registration. Mission 5 shrinks the
  digest's escape list to a count and a pointer once escapes become cases. Mission 6 converts or closes the 69 open
  steer captures. The loop runs at the tick, in lanes or at night, never in a hook. The session-start line stays one
  line, and hook p95, rules size and injected context may not grow.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #7
- Every self-fix, revert, rule change and lens revision runs in a lane or throwaway worktree and lands through the
  lane train with its gates. Nothing edits the live install or the state folder by hand.
- Friction is never cut by lowering the guard: a guard rule change counts only when every held-out true refusal is
  still refused. The #12 tower's guard Mission owns guard precision and its block labels; this tower reads those
  labels and doesn't fork them.
- The loop never grades itself. "Held" needs signals Sampo didn't author: the key absent from later sessions, and
  `sampo outcomes` survival with no revert, re-fix or user correction, as trials.held_fixes already requires. A
  capture dropped to raise precision counts as a miss.
- A revert lane reverts only a self-change whose trial says it failed. It never reverts a user's commit or another
  session's open work.
- Changes to protected core (rules/foreman.md, the guard, the hooks, routing) get a built, evaluated candidate in a
  worktree; whatever the standing core yes doesn't cover waits in the final report.
- Corrections, transcripts and relived sessions stay machine-local. A sensitive project's are read only by loopback
  models and never feed another project's rules.
- The loop, replays and benches run niced under the lane cap and never take the merge train's test slots.

## Done for this tower
gen-0's DONE-WHEN, read for #7. Every #7 exam kind (recur, correction and the three Mission 1 adds) passes its
held-out third at the scorecard's 80% bar on the production model. The history arm beats its measured baseline at a
bar stated before the run. Real sessions use the loop by default: fixes land from Sampo's own signals with no
session asking, and trial verdicts revert or re-fix with no prompt. #7's coverage cells are filled on every surface
it belongs on, the completeness sweep (gen-0 §7) is clean, and two generations in a row find no tier 3-4 #7 gap.
None of this holds today; each critique reports what is still open.
