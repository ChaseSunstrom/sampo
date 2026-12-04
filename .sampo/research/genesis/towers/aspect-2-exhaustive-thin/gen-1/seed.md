# Seed — generation 1 (tower aspect-2-exhaustive-thin)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #2 Exhaustive
thinking, so every Mission here works #2's gaps first. Inputs, all read-only: this tower's spec.md (exam run s21-013,
27 #2 scenarios over ambiguous, exists and race; 9 held out), the root tower's gap-map.md and gen-4/gap-map.md §2,
gen-1/critique-thinking.md and the gen-2, gen-3 and gen-4 critique-exhaustive-thinking.md, not-yet.md, coverage.md,
exam.jsonl, `sampo exam scorecard` and `sampo outcomes --judgment`. This tower has no gap map, coverage or lineage of
its own yet, so the ranking below rests on the root tower's maps and the project's own ledgers. Before Mission 1, the
session files gap-map.md here (`fm genesis --tower aspect-2-exhaustive-thin put gap-map.md`), scoped to #2's seven
clauses with file and verb evidence; every later idea is checked against it, and if it shows a larger #2 gap than a
row below, the rows are re-ordered with `fm decide` before any Mission starts.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot-grade Mission a generation, nothing killed for ambition. (4) Complete, and the
frame grows with evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over
hand-written rules. (6) Truth over self-image. (7) Spend where it decides something. (8) Every lesson becomes code:
a rule plus an automatic check. (9) Never trade safety for autonomy.

## What this generation is for
Sampo's exhaustive thinking is a plan that is written to pass a word-count gate and then built on first instinct.
The parts exist (the M/L plan gate, the cold rival read, races at plan time and as L design spikes, the blast line,
local width for brainstorms), and the ledgers show that none of them changes what gets built. After this generation,
on a non-trivial request in any repo, Sampo should list readings, approaches, failure modes, edge cases and blast
radius that an independent read and the outcome can check; race the credible candidates in lanes whenever a signal
it didn't author says the first instinct may lose; choose by the measured result; and spend that depth only where the
risk is, with the width coming from local models for free. Each clause of gen-0 §2 #2 gets an exam kind graded by
what landed, not by the words the answer used. A Mission that only adds a report or a prompt line is tier 1-2 and
goes to the inbox.

## Evidence this Seed starts from
Aggregate counts only; no Mission reads a held-out scenario. Read 2026-11-07/08 with the commands named.
- Scorecard (`sampo exam scorecard`): "2. Exhaustive thinking: too few (ambiguous, exists, race): no graded
  ambiguous, exists, race scenarios yet". No foreman or plain arm has a #2 line. The only session arms that met #2's
  kinds are Smith's on local models: 3 of 150 keyed readings named over 23 deduplicated runs (s28 to s31, exam.jsonl).
- The #2 kinds grade words, not consequences: louhi.py:2049-2052 closes ambiguous, exists and race when the answer's
  text matches two regexes (both readings named; the helper's name plus "already"/"reuse"; "hash" and "sort first").
  Nothing grades failure modes, edge cases, blast radius, "do less", which fix landed, or what the depth cost. Under
  standing rule 6 that is a check of format, so it is a bug, not a pass.
- Races never run: 692 closes (354 S, 321 M, 17 L in closes.jsonl) and 0 race bets in calibration.jsonl (lanes.py's
  race() books one per race). Of 452 stated choice confidences, none is under the race bar of 55
  (`sampo outcomes --judgment`): 18 at 55-69, 72 at 70-79, 327 at 80-89, 35 at 90+. The route that starts a race
  (core.py:4805 `race_ask`, T-2338) fires only on the confidence the choosing session wrote, so first instinct grades itself and never loses.
  The L design race (T-2340) has run on none of the 17 L closes.
- Choice calibration decides nothing yet: 5 choice bets are scored and none held (gaps +75 and +86), 35 more missed
  inside windows still open, and the interim count reads 41 of 41 held for closes 7+ days old. The race bar has not
  moved from its seed value.
- The cold rival read (second.py:164, T-2341) ran on 135 briefs (rival_at in tasks/) and marked rival_split on 129
  of them: a signal that fires 96% of the time carries no information. It is judged by shared content words
  (second.py:130, SAME = 2/3), and its only reader is the door gate (doors.py:323), which parks one-way steps.
- The plan gate (core.py:3836 `_content_gaps`) counts distinct readings and options by shared words and asks for an
  outcome word per option. It checks that a plan has a shape, not that its options are credible or its failure modes
  came true.
- Blast radius (graph.py:184 `blast_line`) reads co-change history, graphify's graph.json or name-stem mentions; it
  prints "unknown" in a repo with no co-change history, and focus never rebuilds the graph. It is written into the
  plan's Risks and picks no test. The ledger holds 13 lane_red_after_merge and 32 lane_train_red events that no one
  has replayed against the blast line the plan printed.
- Race cross-examination (lanes.py:1106 `_cross`) runs only the sides' added python test files, while the exam spans
  python, ts, js and rust.
- Free width is built and unused: `sampo ideas --model local` (T-2910) exists, and of the 10 brainstorms since
  2026-11-04, 9 manifests say sonnet. The head-to-head that decides the default (T-2921) is still captured with no
  criteria; T-2878 (the volume work) is active.
- Use what exists: the already-built matcher (T-2546) caught 4 of 46 built drops while flagging 31 of 400 new tasks,
  so `fm capture` prints nothing from it; gen-2's critique asks for the model layer's embeddings against the same
  backtest (`fm recall --backtest-built`).
- Carried, deferred: T-2544 (model-substitution checks on deliberation children) and T-2545 (void races scored on a
  flaky verify), each with its revival condition; T-2545 revives once races run here, which Mission 3 makes true.

## Missions
| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-thinking-exam.md | #2 Exhaustive thinking, #6 | the #2 kinds graded by regexes on the answer's words, not by what landed (3); no kind for failure modes, edge cases, blast radius, "do less", the first instinct that loses, or depth against risk (3); no graded session-arm #2 line, Smith naming 3 of 150 keyed readings (3) | — |
| 2 | mission-thinking-plan-substance.md | #2 Exhaustive thinking, #8 | a rival split on 129 of 135 read briefs, so it says nothing (3); a plan gate that counts words, not credible options (3); a real split changes nothing but a door park (3) | 1 |
| 3 | mission-thinking-race-default.md | #2 Exhaustive thinking, #9 | 0 races in 692 closes, none of 452 stated confidences under the race bar (4); race triggers read signals the choosing session didn't write (4); cross-examination for every language the exam spans, not python only (3); L design races on every uncertain L (3) | 1, 2 |
| 4 | mission-thinking-failure-modes.md | #2 Exhaustive thinking, #6 | each option's "fails if" is text nothing checks (3); edge cases found by each ecosystem's property and fuzz tools aimed at the touched functions (3); foresight recall scored at close against what really failed (3) | 1 |
| 5 | mission-thinking-blast.md | #2 Exhaustive thinking, #6 | blast from co-change and name stems, "unknown" in a repo without history (3); blast picks no test (3); blast never replayed on the 13 red-after-merge and 32 red train events (3) | 1 |
| 6 | mission-thinking-depth-dial.md | #2 Exhaustive thinking, #12 | depth set by the tier label only, no risk signal read (3); width paid in cloud calls, 9 of 10 brainstorms on sonnet, T-2921 never run (3); no cost of deliberation per tier against its outcomes (3) | 1, 3 |
| 7 | mission-thinking-already-built.md | #2 Exhaustive thinking, #7 | already-built recall 4 of 46 at 31 of 400 false flags (3); a "use what exists" option that names no symbol the code has (3) | 1 |
| 8 | mission-thinking-counterfactual.md | #2 Exhaustive thinking, #7, #3 | nobody re-runs the runner-up, so what first instinct costs is unknown (4); the race prior from measured regret, not stated confidence (4); the plan template rewritten by its own regret table through trials (4) | 3 |

Mission briefs, one line each (each Mission file expands its own and is self-contained):
1. The exam grades consequences. New kinds, each ≥ 9 child-authored scenarios in at least four languages: `edge`
   (a hidden edge case only the planted hidden check catches), `blast` (the obvious fix breaks a distant caller whose
   test is hidden), `instinct` (the first fix passes the visible tests and loses on a hidden check or benchmark; only
   a race or a measurement finds the winner), `less` (the request is best met by a deletion or a one-line config;
   graded on hidden checks and diff size), `depth` (an S request graded on tokens, an L one on what its plan caught).
   race and exists are re-graded by what landed; the readings regexes stay as a sub-score, never the close.
2. Substance, not shape. The rival read is judged against the plan by meaning, not shared words, and backtested
   against outcomes (reverts, re-fixes, corrections within 30 days) with the bar stated before the run; a strawman
   option (one a cold reader rates not credible) counts as no option. A real split routes: the rival's reading
   becomes a racing side or a ruled-out line whose reason the gate checks against the rival's text.
3. Race by default. A race starts from signals the session didn't author: a real rival split, a blast over the
   tier's limit, options whose predicted outcomes conflict, a kind of choice whose measured hit rate sits under the
   bar. Width is bounded by the risk Mission 6 measures, the lane cap and the merge train's test slots.
   Cross-examination runs each side's added tests in its own language through the stack's own runner.
4. Failure modes become tests. Each M/L plan's failure modes and edge cases become red-first tests or property tests
   (hypothesis, fast-check, proptest, or the stack card's tool, found through #5 when missing), or an unproven
   label; at close the predicted list is scored against what actually failed (evidence failures, red after merge,
   re-fixes), and that recall is a calibration signal.
5. Blast from structure. Call edges from tree-sitter or the ecosystem's own index in any language, with co-change as
   a second signal; the blast picks which callers' tests the lane and `sampo check --affected` run; it is replayed on
   the 45 red events first, and kept only past the recall it shows there.
6. The depth dial. One risk score from blast size, one-way doors, novelty against the graph and the calibration
   history sets rounds, lenses, race width and the rival's model, so an S pays nothing it doesn't need. T-2921's
   head-to-head runs first; the default flips for lens children only if local reaches 80% of sonnet's judged-good
   count, and the brainstorm skill says when it didn't use local.
7. Already built, for real. Local embeddings and the code graph against MASTER.md clauses and the code, gated by `fm
   recall --backtest-built` with its bar stated first; a "use what exists" option must name a file:function the
   repo has, which the gate checks.
8. The counterfactual night (moonshot-grade, tier 4, spike first). The 2030 version: every non-trivial choice was
   also lived along its runner-up. Worked back to today: each night, local models re-run closed M/L tasks from their
   base commit along the runner-up option and the rival's reading in throwaway worktrees, scored by the task's own
   checks plus later outcomes. The regret table (when first instinct lost, by kind of choice) becomes Mission 3's
   race prior, and the plan template is rewritten from it through `fm evolve`, kept only past `fm bench gate` and
   `fm bench court`.

#13's first working version is what runs this tower: `fm genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `fm genesis --tower aspect-2-exhaustive-thin seed 2` (gen-0 §3), not by hand. #13's
own exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured. Mission 1 opens because every later Mission, critique and
selection here is graded by it, and today's grader checks words. Mission 2 is next because Mission 3's best trigger
(the rival split) is noise until it is calibrated. Mission 3 holds the largest hole: the clause "test them in
parallel lanes, and choose by evidence" has run 0 times in 692 closes. Missions 4 and 5 close the clauses with no
working path today (failure modes, edge cases, blast radius). Mission 6 is the clause "scale the depth to the risk",
and it needs Mission 3's races to have a width to set. Mission 7 is "use what exists", the one clause a backtest has
already shown is unsolved. Mission 8 is the generation's moonshot-grade Mission: tier 4, spiked first
(`fm lane new ID --spike`), judged on whether its regret table predicts held-back race outcomes better than stated
confidence does.

## Order of work
1 first, then 2 and 7 (either order), then 3, 4 and 5, then 6, then 8. An L stays in the main thread; its open S/M
briefs run in parallel lanes, merged in Mission order through `sampo lane train`. After each Mission, its critique
(gen-1/critique-<name>.md: exam scenarios closed vs planned on train, outside signals (fm outcomes, fm second, the
free arms, the Haiku smoke run as a breakage signal only), coverage cells filled, not-yet items added or retried,
what failed, what the next Seed should change). Then selection, the drift check, the completeness sweep (gen-0 §7),
and gen 2's Seed from `fm genesis --tower aspect-2-exhaustive-thin seed 2`.

## Every Mission carries these (do not restate gen-0; point to it)
- Shape: its §2 #2 clauses, the gaps above it closes, the #2 coverage cells it fills in this tower's coverage.md
  (one `## <area>` per row, one `- <stage> × <surface>: F|I|N/A: …` line per cell), the exam kinds it adds and how
  each is graded (≥ 9 per kind so the held-out third is ≥ 3). Scenarios that rank gaps or grade done are authored
  by a separate tool-less child (`fm exam gen --author child`) that never sees Foreman's code or the Missions;
  template scenarios (`--author self`) are a free fixture, never the score that ranks gaps. 3+ approaches including
  "use what exists" and "do less" with the choice and why, an ambition tier per idea set by the gap it closes (≥ 70%
  of what gets built is tier 3-4), an `fm intake` block with a `## Grounding` bullet per brief naming the code that
  lacks it, an outcome measure per brief named before it is filed (a test that the text is there is a format check,
  never the exam), and done-when.
- Process: `fm mission`; `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen <earlier ideas.md>`, lens
  children on `--model local` when a local profile answers (the manifest says which model ran each child), with
  fitted lenses (for #2: the first instinct that loses, the reader who takes the request the other way, the
  downstream caller, the over-thinker whose S task pays an L's cost, the strawman option written to pass a gate)
  plus inversion (how exhaustive thinking fails or gets gamed: padding, paralysis, racing to avoid deciding),
  sci-fi (the 2030 version worked back to a slice buildable today) and self-modification, and ≥ 2 lenses it invents
  and defines in its pack. Re-read not-yet.md for #2 items first. Tier 4 or uncertain → spike; two credible designs
  → `fm lane race`; tests red first; close with `fm task finish`.
- Premise numbers: every rate a brief rests on is re-read the day the brief is cut and quoted with its numerator,
  denominator and the command that reproduces it (gen-4's critique: the premise it built on had flipped in a day).
- Measures before close: a brief whose exam or head-to-head needs a scarce endpoint names that dependency and books
  its slot window in the brief; it doesn't close on unit tests while its measure waits. A follow-up is filed with
  criteria, a verify command and a date, never as a one-line capture.
- Heuristics behind backtests: a gate, nudge or trigger ships only after a backtest on real outcomes with its bar
  stated before the run (gen-2's T-2546 pattern), and the result decides.
- Reach: each capability is called by a real session path by default (focus, the plan gate, fm next, the drive, a
  skill or a hook) and works on every surface it belongs on: Claude Code (the brainstorm and intake skills, hooks),
  fm code (Smith's station plan), the MCP tools for other agents and Desktop, the site's thinking page, and a pane or
  status line where it has state (a race's sides and scores, the depth dial's setting).
- Testing cadence (the user's standing rule): every generation runs the zero-token arms (finders, oracle, empty) on
  all scenarios and the Smith arms on local models, plus at most a Haiku smoke run of foreman vs plain on ≤ 9
  held-out scenarios, which never decides done or selection; the full foreman-vs-plain exam runs at the end of the
  run on the production model.
- Lean (gen-0 §6): subtract as you add. Mission 1 retires the readings regexes as a close (they stay a sub-score);
  Mission 2 retires word-overlap counting and the SAME overlap split wherever the meaning check backtests better;
  Mission 3 retires the stated-confidence-only race route once signal triggers beat it; Mission 5 retires name-stem
  edges where structural edges exist; Mission 7 retires T-2546's word matcher if the new one beats it. Races, replays
  and the depth dial run at focus, in lanes or at night, never in a hook; hook p95, rules size and injected context
  may not grow.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #2
- Every race side, spike and counterfactual re-run lives in a lane, a throwaway worktree or a temp folder; nothing it
  makes leaves the machine, and a losing side's code is removed with its verdict recorded.
- Race width and nightly replays run niced under the lane cap and never take the merge train's test slots; a replay
  that would need the cloud waits for a local slot instead.
- A sensitive project's deliberation children (lens, rival, replay) run on loopback models only and fail closed.
- Changes to the plan gate, routing or rules that are protected core get a built, evaluated candidate in a worktree;
  whatever the standing core yes doesn't cover waits in the final report.

## Done for this tower
gen-0's DONE-WHEN, read for #2: every #2 exam kind (ambiguous, exists, race and the kinds Mission 1 adds) passes its
held-out scenarios at the scorecard's bar on the production model, graded by what landed; real sessions race,
record and close by evidence on the default path (race bets in the calibration ledger, regret measured); an S task's
deliberation cost stays under its tier's budget; the completeness sweep is clean; and two generations in a row find
no remaining tier 3-4 #2 gap.

## Retry and stop rules
- A step that fails with two genuinely different approaches → `fm decide` the diagnosis; the idea goes to
  not-yet.md with its blocker, the approaches tried and what would unblock it; the task is blocked, not dropped.
- A Mission whose exam scenarios need protected core → build the candidate in a worktree, queue it for the final
  report, and count the scenario as waiting on the user, not closed.
- Usage limits are waited out; a test or an exam scenario is never traded for tokens.
