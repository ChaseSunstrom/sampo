# Seed — generation 1 (tower model-layer)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (Model layer is this
tower's focus, so its generations work the model-layer gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (its "## Model layer" row) and
gen-4/gap-map.md; the code under plugin/lib/sampo; the project's shadow.jsonl, predictions.jsonl, route.json and
decisions.md; research/models/bench.jsonl and research/callcards/slice.md; the root exam.jsonl and fm exam
scorecard; the gen-1 seeds of the sibling towers aspect-9-orchestration, aspect-8-calibrated-judg and
aspect-12-staying-lean-a. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Model layer" here means every place Sampo chooses, calls, measures or grows a model: the backends it can reach,
the decisions it hands to them, the evidence that lets a model replace a rule, the scaffolds that make a small
model do a frontier model's job, and the model Sampo picks for each piece of work. Sampo already has parts for all of
these:
- Backends: models.py, one stdlib client for OpenAI-shaped, Anthropic and systemone endpoints (models.complete,
  models.embed, models.systemone). It probes local servers (models._probe, served_context), shares the GPU through a
  ledger (models._gpu_take), keeps local backends ahead of cloud ones (models.registry, models.py:1426), refuses cloud
  backends for sensitive repos, and picks a profile by the purposes typed into models.json (models.for_purpose,
  models.py:629, T-3744). The retired and retiring table (models.py:111-182) is "static and dated" (RETIRED_AS_OF
  2026-10-22). doctor.py:717 checks the backends.
- Decisions: models.decide (models.py:1467, bar 0.8) tries the caller's rule first, then each backend cheapest first,
  and books every answer in predictions.jsonl. models.shadow logs the path's own choice: intake type and tier
  (cli.py:332), dedupe (cli.py:356), lead triage (find.py:1139). The night tick answers a few rows
  (models.shadow_pass, night.py:433, cap 5). models.live and models.demote (models.py:1587, 1570) and wilson_lower
  apply the adoption rule. The MCP decide tool calls decide (mcp.py:234).
- Measurement: sampo exam models (louhi.bench_models, louhi.py:1204: decision, embedding, retrieval, loo and verifier
  arms; --adopt writes model-live; --train-jeff trains Sampo's own Jeff LoRA, louhi.py:4821). The Smith arm (smith.py:
  fm code on a local model) runs through fm exam run --agent smith, fm exam taxonomy and fm exam loop.
- Uplift: calling cards (callcards.py; 17 under plugin/cards, 4 of them for code: failing-frame, py-outline,
  py-callers, py-none-guard). fm code picks and runs them itself (smith.py:1093, T-3181). Small-model cards
  (smallcards.py) are playbooks rewritten for 4B–27B models: 24,001 rows in state/cards/cards.jsonl, offered to Smith
  as a phase note (smith.py:1316).
- Routing: lanes.model_route (lanes.py:1593) and the probe-down kept in route.json pick a lane's builder from
  rework history. Today Haiku is the pick for S and M lanes (0/6 and 0/5 probe lanes reworked). Other choices are
  fixed: kalevala.SESSION_MODELS (kalevala.py:186), rune.REVIEW_MODELS (rune.py:3685), second.cheapest
  (second.py:104), sampo bench models --save (bench.recommend, bench.py:593).

What is missing, starting with signals Sampo didn't author:
1. **No use has ever gone live, and the bar trusts a number the model typed.** shadow.jsonl holds 1,430 rows
   (2026-11-01 to 11-08). predictions.jsonl holds 1,041 decide answers. decisions.md has no model-live or
   model-shadow row. Answers that "cleared" the 0.8 bar matched the session's own choice 175 times out of 407
   (intake-type, gpu-qwen4-nothink) and 85 out of 387 (intake-tier). For tier that is 0.22, below the 0.33 a
   three-way guess gets. The only trained decider in the book, jeff-sampo-decide, matched 11 of 13 on type. Adoption
   runs only when a person types sampo exam models --loo --adopt. One bench row says adopt (loo, intake-type,
   kev:4b-q8_0), and no decision row followed it.
2. **The bench may be grading itself.** research/models/bench.jsonl holds 2,092 rows, all from 2026-11-04, and
   nothing has run since. The loo arm scores 1.0 on n=25 for several backends, and bm25 scores 1.0 on intake-tier
   too. The decision arm's best tier score is 0.625 on n=48, against a majority baseline of 0.58 on n=200. When plain
   retrieval scores perfectly on a leave-one-out arm, treat it as a leak until a control shows otherwise. The labels
   are the session's own path, not outcomes, so "agrees with the path" is all any arm measures.
3. **Small models are far from frontier, and nothing closes the gap by default.** Smith's latest run (s31-039,
   jarvis-nothink) found 79 of 192 keyed defects, with 43 false alarms, and fixed 57 of 192. The frontier session
   found 15 of 18 on s31-006. The calling-card pilot (T-3181) went 4/30 with cards against 3/30 without (sign test
   p = 1.0, "not proven"). None of the 24,001 small cards records that a model used it or that it helped. The user's
   standing goal is small models alone at frontier level.
4. **Model choice is typed, not measured, everywhere except lanes.** The plugin holds 109 quoted "haiku", "sonnet"
   and "opus" literals: cli.py 18, rune.py 16, moonscale.py 14, lanes.py 12, kalevala.py 10, second.py 9, and more
   elsewhere. Only lanes choose from outcomes. sampo cost --by-model books all 157 closes of the last 7 days to Opus
   5.5 (73 of them S tier), while the briefs' builder_model says haiku 137, sonnet 145, opus 3. The ledger records
   the model that closed the work, not the one that built it.
5. **The catalogue is hand-kept.** The CLOUD defaults (gpt-4.1-mini, gemini-2.5-flash, llama-3.3-70b-versatile),
   the retired table and each profile's purposes are all typed by hand. claude-sonnet-4-5-20250929 retires on
   2026-11-30, 22 days from now. A model new to a local server gets no benchmark before a use reaches it.
6. **Coverage is thin and stale.** The root coverage.md "## Model layer" row fills 2 of its 64 cells (47 ideas,
   15 N/A), and its file names no longer exist: plugin/lib/fmmodels.py and fmmcp.py are now
   plugin/lib/sampo/models.py and mcp.py. spec.md has no model-layer exam kind. fm exam scorecard reads 0/13.

Every Mission is judged by one question: afterwards, does Sampo choose, for each decision and each piece of work, the
cheapest model that holds, show from outcomes it didn't write that the model holds, and keep raising what small
models can do on their own, with a held-out score that says so? A Mission that only adds a report, or a verb no
session path calls, is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1):
- aspect-9's mission-orch-route owns routing every worker kind. This tower builds the measured table and
  models.pick that it routes on.
- aspect-8's mission-judgment-prior owns calibration per model, harness and kind of work for the session's own
  bets. This tower calibrates backend answers in the decide book.
- aspect-12 owns hook and context cost. No model call goes on a hook path or into the guard.
- Whichever lands first builds the shared part. The other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps go first, and the exam goes first of all, because every critique and selection is
graded by it. At most 8 Missions, one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-models-exam.md | #12, #9, #6 | each model use graded on outcome labels that no model or session typed: tier from the closed task's diff and rework, type from what its commit did, dedupe from whether both captures closed on one commit, lead triage from whether the lead was proven red (3); a shuffled-label control that must score at chance and a near-duplicate check between folds, so the loo arm's perfect scores are proven or removed (3); new exam kinds model-use, uplift and route, child-authored, ≥ 9 per kind, plus a reliability curve and Brier score per backend on held-out rows (3) | — |
| 2 | mission-models-adopt.md | #9, #8, #7 | shadow to live closed by the night run with no session: booked answers graded on Mission 1's labels, and the bar applied to a probability calibrated per backend on the train split instead of the number the model typed (3); a use whose Wilson lower bound beats its path goes live through an fm decide row citing the run, and models.demote runs on the same tick; the first live use read by a real session path: fm intake's tier advice, capture's dedupe, fm find --rank's lead order (3) | 1 |
| 3 | mission-models-uplift.md | #9, #5, #12 | small models raised on Smith's failure classes: each top class from fm exam taxonomy gets a scaffold built for it (a calling card the harness runs, JSON-schema decoding, verify-then-retry, best-of-n under a checker, a smaller step), each kept only on paired held-out runs that pass a sign test (4); every offered card records that it was offered, used and whether its run passed, so the 24,001 small cards are graded and the ones that never help are pruned (3) | 1 |
| 4 | mission-models-capability.md | #9, #12, #8 | one measured table of model × job kind × tier × stack (pass rate, rework, tokens, dollars, latency) built from what Sampo already books: builder_model and outcomes, Smith lines, bench rows, Kalevala sessions, the cost ledger (3); one call, models.pick(job, bar), that the 109 typed literals ask instead, probing one model down the way lanes.model_route does (3); the cost ledger booked to the model that built the work (2) | 1 |
| 5 | mission-models-catalogue.md | #5, #11, #12 | the backends keep themselves current: each reachable server's model list and context read on the night run, purposes read from the model's own card instead of typed into models.json (3); a model new to the registry benchmarked on the train arms in shadow before any use, with its install queued, never downloaded (3); a retired or retiring id in models.json, a CLOUD default or any literal named with its replacement before its date (2) | 1, 4 |
| 6 | mission-models-train.md | #7, #9 | Sampo trains its own small deciders on the night run from outcome-labelled rows (closed tasks, settled bets, decide answers the session overrode) through the existing --train-jeff path, each candidate staged and adopted only by Mission 2's rule (4); a held-out project fold, so a model is never graded on the project it learned from (3) | 1, 2 |
| 7 | mission-models-genesis.md | #13, #1, #10 | fm genesis spec writes a model-layer row for any project that calls a model, with its exam kinds: pinned or retired model ids, prompts with no eval, calls with no timeout, retry or cost bound, secrets in prompts (3); initiative finds these in any repo, each with a red run (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: 15 of the 17 tiered gaps are tier 3–4 (the two tier-2 gaps are Mission 4's ledger fix and Mission 5's
retirement notice), above gen-0 §3's 70%.

## Where each Mission starts

Each Mission names the code it rests on, the record it answers and its session path. The user's steer of 2026-10-30
counts a capability only when a real session path calls it: session start, fm next, the drive, a skill or a hook.

1. **models-exam.** louhi.bench_models (louhi.py:1204), louhi.replay_models (louhi.py:841), the loo arm, and
   shadow.jsonl joined to outcomes.outcomes (fate, rework, survival). Labels come from what happened, never from the
   path or a model. A control that scores above chance is a leak, and it is fixed before any score is used.
   - Before its briefs, this Mission files the tower's gap-map.md. That takes one fm-recon pass per area: backends,
     decide and adoption, bench, Smith and cards, routing, catalogue, training.
   - It also files coverage.md. The Model layer row comes first: all 8 stages × 8 surfaces, each cell F, I or N/A,
     grounded in a file that exists today, which replaces the root row's dead file names.
   - The scenarios that grade come from fm exam gen --author child. Its own templates are a free fixture only.
   - Session path: fm exam scorecard, which the next Seed and fm next read.
2. **models-adopt.** models.shadow_pass, models.decide, models.live, models.demote, wilson_lower, and the --adopt
   writer at louhi.py:1426.
   - Calibration is fitted on the train split, kept per backend and use, and refitted when the backend's model
     changes. The bar then reads the calibrated value.
   - Answers advise and proof decides: T-2486's test that the guard and the evidence gates import no model stays green.
   - Session path: fm intake (cli.py:332 already writes the row), capture's dedupe (cli.py:356) and fm find --rank
     (find.py:1139).
3. **models-uplift.** smith.py (the cards offer at smith.py:1093, phase_note at smith.py:1316), callcards.pick
   (callcards.py:1106), smallcards.py, fm exam taxonomy and fm exam loop.
   - Pairs use the same held-out scenarios with the scaffold on and off. "Proven" needs at least 40 pairs, the T-3181
     brief's own bar.
   - Runs go on local models ($0), niced, and never take the merge train's test slots.
   - Session path: fm code on a local profile and fm run's local lanes. A scaffold that wins is on by default.
4. **models-capability.** lanes.model_route and route.json, kalevala.SESSION_MODELS, rune.REVIEW_MODELS,
   second.cheapest, moonscale.WRITERS, bench.recommend and cost.py.
   - Each literal it replaces goes in the same task: subtract as you add.
   - Session path: every spawn goes through models.pick: a lane brief, a Kalevala step, a review child, an ideas
     child. fm cost --by-model reads builder_model.
5. **models-catalogue.** models._probe and _tags, served_context, registry, doctor.py:717, the retired and retiring
   tables, and for_purpose.
   - Outside material: only the model-list endpoint of a provider the user already keyed, and gen-0 §5's targeted
     form for a deprecation page.
   - Session path: the night tick and fm doctor. Session start names a retiring id that is still in use.
6. **models-train.** --train-jeff (louhi.py:4821), research/models/jeff-sampo-decide.json, and sampo exam models
   --jeff/--holdout (cli.py:8625).
   - Training is local, shares the GPU through models._gpu_take and runs niced. Nothing trained is swapped in live
     except through Mission 2.
   - Session path: the night run.
7. **models-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, where no model-layer kind exists yet.
   models.retired becomes the finder's table for retired ids in any repo.
   - Its exam: held-out generated projects that call models, with those defects planted, which the tower fm genesis
     runs there has to close.
   - Session path: fm find --rank in any repo and fm genesis draft.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: motor learning. A new skill starts in the cortex: slow, deliberate and costly. With practice the
  cerebellum and basal ganglia take it over. They run an efference copy that predicts each movement's result, and
  they hand control back only on a prediction error. Borrow the mechanism and say what it becomes for a model
  layer. One candidate to weigh, not a pick:
  - A small local model shadows every step a frontier session takes, as an efference copy that predicts the next
    tool call and its result.
  - For each step kind where its prediction error stays under a bar on held-out sessions, that step moves down to
    the small model.
  - The frontier model watches only for surprise, so Sampo's work moves to cheaper models skill by skill, from
    evidence.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`. fm genesis novelty marks
  the obvious ones by a cold read. The pick is spiked. A failed spike goes to not-yet.md with its blocker and is
  never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**:
  - its capability lines from gen-0 §2, and the gap-map rows and coverage cells it closes;
  - the exam kinds it adds and how each is graded. The scenarios that grade and rank gaps are authored by a separate
    tool-less child (fm exam gen --author child) that never sees Sampo's code or the Missions. Template scenarios
    (--author self) are a free fixture only. Each kind gets ≥ 9 scenarios, so the held-out third is ≥ 3;
  - 3+ approaches, with "use what exists" and "do less" among them, and the choice and why;
  - tier 3–4 for at least 70% of what it builds, each tier backed by the gap it closes;
  - an fm intake block with one '## Grounding' bullet per brief, its session path, and done-when.
- **Process**:
  - fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6, with lenses fitted to
    the model layer: the small model with a 32k context, the operator whose GPU is shared, the sensitive repo,
    the bill;
  - plus inversion (how a model use fails or gets gamed: a bar cleared by a confident wrong answer, a bench whose
    labels the system wrote), sci-fi (the 2030 version, worked back to a slice buildable today),
    self-modification, and ≥ 2 lenses of its own, defined in its pack;
  - not-yet.md read first;
  - tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race;
  - red-first tests; fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30):
  - Each generation runs the zero-token arms: finders, oracle, empty.
  - Local-model arms cost no tokens. They run as wide as the GPU ledger allows, niced, and they are graded like any
    other arm.
  - A Haiku smoke run of foreman against plain covers at most 9 held-out scenarios, and it never decides done or
    selection. The full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at:
  - the 109 model literals, which models.pick folds into one table;
  - the hand-kept retired table, if Mission 5 reads it from the source;
  - the small cards that no graded run ever used;
  - bench arms a control proves leaky.
  Each goes only with evidence. Hook p95, rules size and injected context may not grow. A model call never runs on
  a hook path.
- **Safety**:
  - models advise, proof decides;
  - sensitive repos resolve local backends only;
  - installs go through the install queue;
  - the machine's 16 cores and one GPU are shared with up to ~100 agents.
- **Outside material**: one fm research ask per stuck gap and the indexed sources (fm lib search), the targeted
  form gen-0 §5 allows.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

1. Mission 1 comes first: gap-map.md and coverage.md, then the labels and controls every other Mission is graded
   on.
2. Then Missions 2, 3, 4 and 7 run in parallel lanes, up to fm lane max.
3. Mission 5 starts once 4 is merged, and Mission 6 once 2 is merged. The moonshot runs beside them.

The user's steer of 2026-10-31: independent Missions run in parallel lanes and are merged in table order.

After each Mission comes its critique, gen-1/critique-<name>.md, which covers:
- scenarios closed against planned;
- outside signals: fm outcomes, fm second, foreman vs plain on held-out, live agreement on outcome labels;
- coverage cells filled, and not-yet items added or retried;
- what failed, and what the next Seed should change.

After all Missions: selection, the drift check, the cross-cutting review and the completeness sweep (gen-0 §7). Then
gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis. The idea goes to not-yet.md
  with its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree and fm ask ID
  core queued for the end. It counts as waiting on the user, not closed.
- A local backend that is down or busy → wait or use the next local one. Never fall through to a paid model for a
  job whose arm is local-only.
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
