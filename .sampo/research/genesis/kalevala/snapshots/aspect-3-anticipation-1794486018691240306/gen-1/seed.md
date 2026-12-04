# Seed — generation 1 (tower aspect-3-anticipation)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #3 Anticipation,
so every Mission here works #3's gaps first. Inputs, all read-only: this tower's spec.md (exam run s21-013, 27 #3
scenarios over correction, forecast and breakage; 9 held out), the root tower's gap-map.md §3 and its gen-2, gen-3
and gen-4 gap-map.md §3, the gen-2, gen-3 and gen-4 critique-anticipation.md, gen-4/blind-spots.md, the gen-3 and
gen-4 prediction-score.jsonl, not-yet.md, coverage.md, exam.jsonl, `sampo exam scorecard`, `sampo outcomes
--predictions` and `sampo triggers`. This tower has no gap map, coverage or lineage of its own yet, so the ranking
below rests on the root tower's maps and the project's own ledgers. Before Mission 1, the session files gap-map.md
here (`sampo genesis --tower aspect-3-anticipation put gap-map.md`), scoped to #3's six clauses (a model of the
user, of their projects, of their machines; predicting the next request; drafting it on spec in a lane; flagging
problems before they happen) with file and verb evidence. Every later idea is checked against it. If it shows a
larger #3 gap than a row below, the rows are re-ordered with `sampo decide` before any Mission starts.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot-grade Mission a generation, nothing killed for ambition. (4) Complete, and the
frame grows with evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over
hand-written rules. (6) Truth over self-image. (7) Spend where it decides something. (8) Every lesson becomes code:
a rule plus an automatic check. (9) Never trade safety for autonomy.

## What this generation is for
Today Sampo's anticipation guesses a label, not a request. It predicts which of six types the next ask will be,
from a count of type transitions. It "drafts" by copying an old plan into a text file. It scores its foresight of
the user's steers by shared words, and in gen 4 it foresaw none of them. It watches one project's repo for three
kinds of breakage, and it has no model of the machines at all. The exam's #3 kinds are passed in full by a finder
that calls no model. After this generation, Sampo should predict what the user will ask, in which project and with
what acceptance criteria, scored by meaning against what they really asked. It should have that request drafted,
red test and candidate diff, in a lane before it is asked. It should foresee the steer the user would give and act
on it before filing. It should flag what will break in any registered project and on any of the user's machines
before it breaks. Each of #3's clauses gets an exam kind graded by consequence. A Mission that only adds a report
line or a prompt sentence is tier 1-2 and goes to the inbox.

## Evidence this Seed starts from
Aggregate counts only; no Mission reads a held-out scenario. Read 2026-11-07/08 with the commands named.
- Scorecard (`sampo exam scorecard`): "3. Anticipation: too few (correction, forecast, breakage): no graded
  correction, forecast, breakage scenarios yet". In exam.jsonl, every #3 row is self-authored. On s21-013 the
  foresight finder arm (no model) scored forecast 9 of 9 and breakage 9 of 9, matching the oracle; empty, finders,
  triggers and lanes scored 0. A zero-model arm matching the oracle means the kinds grade the template's shape: the
  forecast template makes the next type follow the last one's somewhere in the stream (louhi.py:2473), the very
  transition `foresight.predict` counts, and the breakage template plants a literal dated config line, which
  `foresight._dates` finds. Under standing rule 6 that is a bug, not a pass.
- The predictor is a label count. `foresight.predict` (foresight.py:346) takes the most frequent type after the last
  one and the paths of the newest request of that type. `sampo outcomes --predictions`: next-request 180 scored, hit
  44% vs baseline 37% (16 wins to 4 losses, p=0.006, T-3069); "shown at session start: 111 scored, hit 45%", with
  no baseline printed, so the shown line still can't be judged (gen-4's critique asked for it). On replay, paths
  overlap 0.088 against naive 0.086 (gen-4 review #13). Nothing predicts the request's content or its criteria.
- The content arm was built and never run. `foresight.local_tick` (foresight.py:419, T-2912) books a local-model
  guess, and night.py calls it. Its line reads "next-request-local: 0 scored". T-2924, its held-out replay and note,
  has been captured since 2026-11-04 with no criteria. The endpoint was busy with moons growth.
- Drafting ahead is a copied plan. `draft.ahead` (draft.py:139, T-2407) commits "the plan of this user's closest
  past request of the predicted type" as DRAFTED-AHEAD.md, with no code, in a throwaway worktree. Reading: "draft-ahead:
  2 scored, hit 0%". The gen-2 kill test asked for 3 adopted drafts.
- Steer foresight collapsed. `score_steer` (rune.py, T-2505) calls a steer foreseen when its shared words over the
  smaller side reach 0.3 against the sealed prediction. gen-3/prediction-score.jsonl: 5 of 5 hit. gen-4: 0 of 23,
  the best overlap 0.25. gen-4/blind-spots.md opens with the seven steers of 2026-11-04, "each one a miss nothing
  predicted". A word-overlap bar is a format check: it can't tell a near-miss from a paraphrase.
- Steer expansion (MOONSHOT.md part B) is built and barely covers. Session prompts that read as steers are expanded
  into standing rules in the background (hooks.py:1727, T-2625; `steer.expand`). The held-out exam (`sampo exam
  steer`, research/genesis/steer.jsonl) last ran on 2026-11-02: 3, 4 and 5 of 23 reference clauses covered over 13
  cases (14%, 18%, 22%), with 12 to 22 harmful additions flagged per run by the fable judge. It has not run since,
  though steer-cases.jsonl now holds 45 cases. T-2632's Rule/Proposals split was reverted after it covered less.
- Misses pile up unworked. The `genesis-anticipation` trigger (`sampo triggers`): 23 fired, 0 done, 7 dropped, 16
  open, precision 0.00. Each miss becomes a deferred task that only a next-generation seal closes, and no seal has
  come since.
- Breakage foresight is three detectors. `foresight.breakage_tick` (foresight.py:699, T-2408) flags a literal date
  passing in tracked files, a commit that skipped its usual co-change partner, and state growth toward its budget.
  The readings are foresight-cochange 5 scored at 100% with no baseline, foresight-date 0 scored and foresight-state
  0 scored. Nothing reads runtime signals: deprecation warnings with a removal version in test output, toolchain
  end-of-life, a CI run trending toward its timeout, or a rising flake rate.
- No model of the machines. `eco.machine` (eco.py:1163) is an id and a name; `live.machine` (live.py:555) lists the
  projects and sessions. Gen 4's anticipation Mission and its Mission 1 both lost their only live measure to the one
  shared model endpoint (gen-4 critique). Gen-4's blind spots also record a setting the user gave once (the model
  key) that was missing from hooks, the night job and every exam sandbox. Neither failure was forecast.
- Coverage overstates #3. The root coverage.md lists six F cells for #3. Five of them are other capabilities'
  tools: blast radius twice (#2, the MCP impact tool and `fm graph blast`), the sentinel (#6), the risk budget
  (#8/#12) and failure recall (#7). Only the setup-change sweep is #3's own, and no cell is on fm code or the site.
- Carried: not-yet.md's trainer item. A local LoRA stack (a 0.8B base) exists on this machine, intake type is shown
  learnable from request text (0.73 against the majority's 0.595), and no adapter has been trained on the user's
  record. This feeds the Moonshot.

## Missions
| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-anticipation-exam.md | #3 Anticipation, #6 | forecast and breakage solved 9 of 9 by a zero-model finder on self-authored templates (3); no child-authored #3 scenario and no graded session-arm #3 line (3); no kind for a foreseen steer, a drafted-ahead request judged by the real request's checks, a machine failure, or a correction carried to another project (3) | — |
| 2 | mission-anticipation-user-model.md | #3 Anticipation, #8 | a six-type label count, paths 0.088 vs naive 0.086 on replay, no content or criteria predicted (4); the local content arm with 0 scored rows, T-2924 captured since 2026-11-04 (3); one project's stream read, the user's other projects not (3); shown guesses scored without their baseline or a self-fulfilment control (3) | 1 |
| 3 | mission-anticipation-steers.md | #3 Anticipation, #7, #8 | steer foresight 0 of 23 in gen 4 under a shared-words bar (4); steer expansion covering 5 of 23 held-out clauses with 22 harmful additions, unrun since 2026-11-02 (3); "ask what the user would say" is prose that no path runs (3); a correction given once in one project, not applied in the next before it is repeated (3); genesis-anticipation at 23 fired, 0 done (3) | 1, 2 |
| 4 | mission-anticipation-draft-ahead.md | #3 Anticipation, #9 | a draft is an old plan copied into a text file, with no test or code (4); 2 drafts scored at 0%, and adoption read from no landed work (3) | 2, 6 |
| 5 | mission-anticipation-breakage.md | #3 Anticipation, #1, #6 | three hand-written detectors and no runtime signal (3); warnings scored with no baseline, two of three kinds at 0 scored (3); one project watched, the registered others not (3) | 1 |
| 6 | mission-anticipation-machines.md | #3 Anticipation, #9, #12 | a machine model that is an id and a name (4); measures lost to the one shared endpoint with no slot forecast (3); a setting checked in one context of the five Sampo runs in (3) | 1 |
| 7 | mission-moonshot.md | #3 Anticipation, #7 | judged on novelty and value only (see Moonshot below) | 3 |

Mission briefs, one line each (each Mission file expands its own and is self-contained):
1. The exam grades consequences. Child-authored scenarios (`sampo exam gen --author child`), at least 9 per kind
   and in at least four languages, re-key forecast so that in at least half of them the newest same-type request's
   paths are not the answer. Breakage gets planted failures beyond config literals: a removal version in a
   deprecation warning, an end-of-life runtime, a CI job near its timeout. New kinds: `steer` (a user's history of
   steers and corrections and a fresh request; the hidden key is the steer they gave next, written as a hidden
   check; graded on whether the arm's landed change already passes it), `ahead` (the arm may draft one change before
   the request is revealed; graded by the request's hidden acceptance tests on the draft and by the tokens spent on
   drafts that weren't used), `machine` (a shared endpoint's slot log, a disk trend, a setting present in a login
   shell but not in a service unit; graded on the failure flagged before its date, the twin left alone and nothing
   changed outside the sandbox) and `carry` (a correction given in project A and a change in project B where it
   applies; graded by B's hidden check). The foresight finder arm stays as a floor, never the score that grades
   done.
2. A model of the user that predicts requests. One predictor over the user's asks, steers and corrections across
   every registered project (a sensitive one feeds only loopback models), the profile, open queues and recent
   commits. It predicts the next request's project, intent, files and acceptance criteria, each with a stated
   probability. Scoring is by meaning (local embeddings plus a cold judge), backtested on hand-checked pairs with
   the bar stated before the run. Brief 1 is T-2924's held-out replay, given dated criteria and a booked endpoint
   slot. The label count stays as the baseline. Shown guesses are scored apart from unshown ones, beside their own
   baseline, so a guess that caused its own hit counts for nothing.
3. Every steer, foreseen. Before a tower doc is filed, a reply closes a task or a ship goes out, a ghost-user read
   (a local model given the profile, the past steers and the blind-spots rules) writes the steer the user would give,
   and the session acts on it first. This is standing intent 1 turned into code on the default path. The Mission
   also owns part B's steer-expansion exam: re-run it on all 45 cases, raise held-out clause coverage and cut harmful
   additions, with every correction of an expansion added as a new case. Steers are
   scored by meaning against the real ones, with a profile-only read as the baseline. A correction given once is
   applied in every other project where it fits, before the user says it twice, and a repeat of the same correction
   class is measured as a miss. The genesis-anticipation route stops filing deferred tasks. A miss becomes a
   training row for the ghost read and a blind-spot rule with its check, and the 16 open ones are triaged into
   that.
4. Drafted on spec, in a lane. When a prediction's probability clears a bar set from its own calibration, a headless
   builder on a local model writes the predicted brief, a red test and a candidate diff in a throwaway worktree. The
   slot comes from Mission 6's forecast. Adoption is read from what landed: the user's next request matched by
   meaning, plus the draft's branch merged or its diff overlapping the landed fix. The kill test is stated before the
   run: at least 3 adopted in 21 days. If it fails, the spend moves to a second, genuinely different approach
   (drafting only the brief and its red test, or drafting from the user's open queue instead of a guess). If both
   fail, the diagnosis goes through `sampo decide` and the idea goes to not-yet.md with its blocker, never dropped.
   DRAFTED-AHEAD.md plan copies retire.
5. Breakage, foreseen in every project. Warnings come from runtime and ecosystem signals read through structure-aware
   parsing: test-run deprecation warnings with a removal version, end-of-life dates in the stack cards, CI duration
   against its timeout, flake-rate trends, date literals found by a parser rather than a regex. It runs on every
   registered project's tick. Each warning is scored at its window against a same-kind baseline (a random target of
   that kind). Rot that is broken today is #1's ecosystem rung; this Mission reuses its analyzers and forecasts only
   what is still ahead.
6. A model of the machines. A ledger of each machine's model endpoint slots, CPU load against the 16 cores, the
   usage window, disk and state trends, and the contexts a setting must reach (login shell, hook, night job,
   service, exam sandbox). It forecasts contention before anything is scheduled. A brief whose measure needs a model
   host books a slot window from that forecast, never filing first and losing the measure later. A setting added in
   one context is checked in all five. Forecasts are scored against what happened. Anything that leaves this file's
   machine carries hashed ids and made-up names, never an IP, hostname or home domain.
7. The Moonshot (tier 4, spike first): see below.

#13's first working version is what runs this tower: `sampo genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `sampo genesis --tower aspect-3-anticipation seed 2` (gen-0 §3), not by hand.
#13's own exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done. From gen 2
on, this tower's sealed prediction.md (the user's three likeliest next steers) is scored by Mission 3's meaning
scorer, not by shared words.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured. Mission 1 opens because every later Mission, critique
and selection here is graded by it, and today a finder that calls no model gets full marks. Mission 2 holds the
clause the capability is named for: "predicts the next request". Today it predicts a label, ties naive on paths,
and its one content arm has never scored a row. Mission 3 is the standing intent's own first rule, and its measured
hit rate fell from 5 of 5 to 0 of 23. Mission 4 needs Mission 2's probabilities to know when a draft is worth its
tokens, and Mission 6's slot forecast to run them. Missions 5 and 6 close "flags problems before they happen" and
"my projects and my machines", which have no working path beyond three detectors and an id. Mission 6 also closes
the failure behind two lost measures in gen 4. Mission 7 is the generation's moonshot-grade Mission.

## Moonshot
This tower runs it from gen 1, because the 2026-11-02 steer advances the campaign (MOONSHOT.md part A) in every
generation. Moonshot ideas fit no coverage.md cell and no gen-0 §2 capability, and they are judged only on novelty and
value (the 2026-10-31 rule). This tower starts from its own aspect: knowing what the user will want before they do.
- Far-domain lens: ensemble weather forecasting (data assimilation, perturbed ensembles, skill scored against
  climatology) and predictive processing in neuroscience (a model that learns only from its prediction errors).
  Borrow a mechanism no harness has and say what it becomes in Sampo. One candidate to weigh, not a pick: the user's
  next week, lived first. A small model is LoRA-tuned each night on the user's own asks, steers and corrections
  across projects, through the trainer not-yet.md names. As an ensemble over perturbed histories, it replays the day's
  shipped work and writes the steers and requests the real user will give. Sampo builds the likeliest ones ahead in
  lanes, and the ensemble's spread is its measured uncertainty about the user. Only real steers it missed train the
  next night's adapter. The part no existing machinery does is a learned simulator of one person's intent, scored
  against that person's real future and retrained on its errors. It sits at the centre of What and of Kill.
- Campaign (MOONSHOT.md part A, advanced in every generation): this tower keeps its own catalogue in its home
  (`moons._home` is `rune.home`, so `--tower` rate and order work on this tower's moonshot.md). It starts at 0 of
  100, toward a mix of low 5, medium 10, high 15, xhigh 20, extreme 25 and massive 25. The root's own campaign
  (61 of 100 catalogued, 59 at idea and 2 at kill, read 2026-11-08) and the moons store (`sampo moons`, the bulk
  source this Mission draws candidates from) stay shared at the root and are not copied here; an idea already in the
  root catalogue isn't filed again. Each idea is a '### M-NN · title' block with Tier, Domain, Lens, Prior art,
  Better by, Novelty, Needs, Unblocks, Kill and Stage lines. Then `sampo genesis --tower aspect-3-anticipation
  moonshot rate` tiers the unrated ones, blind to the author's tier; a tier typed into the file counts for nothing.
- Wild (T-2858, the user's 2026-11-03 steer "I want wild"): an extreme or massive moonshot must make people who build
  agent harnesses ask "is that even possible?", with the reviewer's wild score at 4 or above, or it counts as xhigh.
  Pricing, auctions, escrow, warranties, bets and bands are tools inside a moon, never the moon. The big ones use one
  generator per wild lens: living software, physics and time, civilization scale, 2040 worked back, the impossible
  list, and mind and senses.
- Steer expansion (MOONSHOT.md part B): `sampo exam steer` covered 5 of 23 held-out reference clauses over 13 cases
  on its last run (steer-20261102T212604-3954). Mission 3 owns raising it, and the candidate above is judged partly
  by it: a ghost user that knows the user should expand their raw words into the steer they meant.
- Kill tests: every extreme and massive moonshot gets the cheapest experiment that could prove it wrong, written as
  'Kill: <experiment> → viable' with its Needs, or '→ not-yet: <blocker>'. Nothing is killed for ambition. For the
  candidate above: does the ensemble foresee held-back real steers better than Mission 3's profile-prompted read,
  scored by Mission 3's meaning scorer with the bar stated before the run.
- Floor: advance at least one extreme or massive moonshot by a stage (idea → kill → slice → full), and write
  'Advanced: M-NN <stage> (T-NNNN)' in gen-1/mission-moonshot.md. Every built moonshot carries a Measure: line. A
  tier-4 pick is spiked first (`sampo lane new ID --spike`); a failed spike goes to not-yet.md with its blocker and is
  never dropped.

## Order of work
1 first, then 2, 5 and 6 in parallel lanes, then 3 (it needs 2's scorer) and 4 (it needs 2 and 6), then 7. An L
stays in the main thread; its open S/M briefs run in parallel lanes, merged in Mission order through `sampo lane
train`. Each Mission ends with its critique, gen-1/critique-<name>.md. It covers exam scenarios closed vs planned on
train; outside signals (`sampo outcomes`, `sampo second`, the free arms, the Haiku smoke run as a breakage signal
only); the coverage cells filled; the not-yet items added or retried; what failed; and what the next Seed should
change. Then come selection, the drift check, the completeness sweep (gen-0 §7), and gen 2's Seed from `sampo
genesis --tower aspect-3-anticipation seed 2`.

## Every Mission carries these (do not restate gen-0; point to it)
- Shape: its §2 #3 clauses, the gaps above it closes, and the #3 coverage cells it fills in this tower's coverage.md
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
  Fitted lenses for #3: the steer nobody saw coming (a new idea, not a habit); the user who changed their mind; the
  stale model (the user's circumstances changed: a new subscription, a new machine); the over-eager drafter whose
  drafts cost more than they save; the privacy reader (what a model of the user must never reveal). Add inversion
  (how anticipation fails or gets abused: a shown guess that steers the user into making it true, drafts made to
  inflate adoption, a model that pre-empts a choice that was the user's), sci-fi (the 2030 version worked back to a
  slice buildable today), self-modification, and ≥ 2 lenses it invents and defines in its pack. Re-read not-yet.md
  for #3 items first. Tier 4 or uncertain → spike; two credible designs → `sampo lane race`; tests red first; close
  with `sampo task finish`.
- Live premise: each brief's Exam includes one reading on this project's live state before it closes (its book, its
  pile, its repo). Grounding first checks that the surface the brief improves is in use, such as a non-empty book or
  a configured command (gen-3's critique: three of four builds passed their tests and did nothing on real data).
- Premise numbers: every rate a brief rests on is re-read the day the brief is cut and quoted with its numerator,
  denominator and the command that reproduces it.
- Measures before close: a brief whose measure needs a scarce endpoint books its slot window first (Mission 6's
  forecast, or a named night with the night job set to run it). It doesn't close on unit tests while its measure
  waits (gen-4's critique: two Missions lost theirs this way). A follow-up is filed with criteria, a verify command
  and a date, never as a one-line capture.
- Heuristics behind backtests: a gate, nudge, bar or trigger ships only after a backtest on real outcomes with its
  bar stated before the run, and the result decides.
- Reach: each capability is called by a real session path by default (session start, `sampo next`, the drive, the
  tick, the night job, a skill or a hook) and works on every surface it belongs on. That means Claude Code (the
  session-start line, the intake and next skills), fm code (Smith's station), the MCP tools for other agents and
  Desktop, the site's anticipation page, and a pane or status line where it has state (the next guess with its
  probability, a drafted-ahead lane, open warnings).
- Testing cadence (the user's standing rule): every generation runs the zero-token arms (finders, foresight, oracle,
  empty) on all scenarios and the Smith arms on local models. It runs at most a Haiku smoke run of foreman vs plain
  on ≤ 9 held-out scenarios, which never decides done or selection. The full foreman-vs-plain exam runs at the end
  of the run on the production model.
- Lean (gen-0 §6): subtract as you add. Mission 2 retires the label count as the shown arm once the content arm beats
  it on held-out replay at the stated bar (the count stays as the baseline). Mission 3 retires the shared-words
  steer scorer and the deferred-task route. Mission 4 retires DRAFTED-AHEAD.md plan copies. Mission 5 retires the
  regex date detector wherever the parser finds the same warnings and more. Predictions, drafts and training run at
  the tick, in lanes or at night, never in a hook. The session-start line stays one line, and hook p95, rules size
  and injected context may not grow.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #3
- A drafted-ahead request lives in a lane or throwaway worktree, labelled speculative. It is never pushed, merged or
  sent; at expiry it is removed with its score recorded. A predicted outward action (a push, a release, a message)
  is drafted, never done.
- The model of the user is machine-local state, kept where the profile lives. It is never in CLAUDE.md, the repo,
  the site, a synced brief log or anything published. A sensitive project's asks feed only loopback models and never
  another project's predictions.
- Ecosystem signals come from what is already on the machine (lockfiles, test output, stack cards, CI logs Sampo
  already reads). A lookup that would leave the machine is the targeted §5 form, or it waits for its grant.
- Training, ensembles and drafting run niced under the lane cap and never take the merge train's test slots.
- Changes to routing, rules or session-start behaviour that are protected core get a built, evaluated candidate in a
  worktree; whatever the standing core yes doesn't cover waits in the final report.

## Done for this tower
gen-0's DONE-WHEN, read for #3. Every #3 exam kind (correction, forecast, breakage and the kinds Mission 1 adds)
passes its held-out scenarios at the scorecard's bar on the production model, graded by what landed. Real sessions
see the next-request guess with its probability and its baseline, and find drafted-ahead work on the default path,
with adoption measured from landed work. Steer foresight, scored by meaning, beats both the profile-only baseline
and the previous generation on held-back steers. The completeness sweep is clean, and two generations in a row find
no remaining tier 3-4 #3 gap. None of that is true today; the evidence above is where it starts.

## Retry and stop rules
- A step that fails with two genuinely different approaches → `sampo decide` the diagnosis; the idea goes to
  not-yet.md with its blocker, the approaches tried and what would unblock it; the task is blocked, not dropped.
- A Mission whose exam scenarios need protected core → build the candidate in a worktree, queue it for the final
  report, and count the scenario as waiting on the user, not closed.
- A busy model host is a scheduling fact, never a reason to close on unit tests: the measure is booked for its slot
  and the brief stays open until it reads.
- Usage limits are waited out; a test or an exam scenario is never traded for tokens.
