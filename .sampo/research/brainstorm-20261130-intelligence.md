# Brainstorm 2026-11-30: a smarter Sampo at flat cost (T-8878)

**Question.** How can Sampo's intelligence and quality rise far above a single frontier-model session, without raising cost or slowing anything down, using local models such as the 27B on the LAN box?

**Answer in one paragraph.** A 27B model will not out-reason a frontier model call for call: on its own it passes 4 of 88 exam scenarios, and its act-turn parse rate is 89.1% against a 95% gate. What can beat a frontier session is the *system* around the models. Sampo should check its work against things that cannot be fooled: tests, old-versus-new runs, and the ledger of past outcomes. It should choose between candidates where they disagree, spend extra compute only where candidates disagree, and learn from every close. Most of this stays off the critical path; the one exception, a distinguishing step, runs only when candidates disagree. The slate below builds those levers. Each one is priced, not free: it adds a model call only where candidates disagree or a finding exists, and it turns itself down when its measured payback is negative. Cost stays flat only if the fix rounds it saves outweigh those calls; the payback meter (T-8996) checks that on the ledger.

**Method.** `sampo ideas --rounds 4` ran with 8 lenses: verifiers, test-time compute, ledger learning, memory, orchestration, cost guard, bold bets, and grid. It produced 444 ideas, which merge into 26 clusters. Each cluster was grounded in the code (file and line in the intake block), then scored and marked build, fold, or skip.

## The slate: 9 FEATURE tasks (one intake block)

| # | Feature | Clusters | Why it pays |
|---|---|---|---|
| 1 | Distinguishing tests pick between candidates that disagree. Shadow parity uses a sequential test. Sampling stops when candidates collapse. One `sampo select` verb. | C1, C20, C25 | Selection among samples is the main way a small model beats a big one. It costs a model call only on disagreement. |
| 2 | Differential checks on changed functions, and a verifier that abstains when unsure. | C2, C3 | Today's verifier scores AUC 0.555 over 590 closes, close to chance. Abstaining keeps the verdicts it does give precise. |
| 3 | Clean ledger labels, score predictions against outcomes, and rank recall by what builders used. | C4, C8, C22 | Bench, exam and fixture rows currently pollute the learning data. Every model trained on the ledger improves once they are removed. |
| 4 | Briefs carry the likely files. Each review finding becomes a failing test before its fix round. Split children must cover the parent's files. | C6, C7 | Fix rounds are the largest rework cost. A finding with a red test is fixed once. |
| 5 | Calls to the LAN model keep it loaded, reuse the prompt prefix, constrain JSON output, and pause cleanly when the box is down. | C9, C10 | A cold call takes 168 to 235 s, and JSON breakage fails the parse gate. Both are fixed without extra spend. |
| 6 | A payback meter turns down features that cost more than they save. An exact cache answers repeated model calls. | C13, C26 | This is the cost guard that lets the other features ship without raising spend. |
| 7 | Exams flag contamination and report a cost-versus-pass front with always-valid intervals. | C16 | Honest measurement: no gain gets claimed from a leaked answer or an early stop. |
| 8 | Review lenses earn their place: a yield ledger per lens, a same-family check, and review of sub-steps as they are committed. | C23 | Skipping lenses that never pay cuts review cost. Same-family blind spots get named. |
| 9 | Trains batch coupled lanes together, and every lane writes a heartbeat that doctor and recover read. | C14, C24 | Joint reds are met once. Stuck lanes are found directly instead of by indirect signs. |

Filed: T-8991, T-8992, T-8993, T-8994, T-8995, T-8996, T-8997, T-8998, T-8999 (filed 2026-11-30 at 18:41; an intake repeated the same slate later that day, and its copies were dropped as duplicates).

| Task | Cost effect | Speed effect |
|---|---|---|
| T-8991 select | Adds a model call only when two passing candidates disagree, under its own USD cap; sampling stops early when candidates collapse, so it saves calls. | Adds wall time only on disagreement; agreeing candidates take no extra step. |
| T-8992 differential and abstain | No model call: generated inputs run in the existing check sandbox. Fewer wrong verdicts means fewer fix rounds. | Time-bounded, and kept off the train's critical path. |
| T-8993 ledger labels and recall | No model call. Cleaner training rows; recall ordering changes but brief size does not. | None on the critical path. |
| T-8994 likely files and finding tests | One cheap-model call per MEDIUM-or-worse finding, and none when a lane has no findings. A finding fixed once against a red test replaces repeat fix rounds (each a full builder session). | One extra check run per fix round; a red test before the round saves re-review. |
| T-8995 LAN model calls | No added spend. Fewer repair retries on bad JSON. | Keep-alive avoids the 168 to 235 s cold reload; one probe replaces a timeout per call when the box is down. |
| T-8996 payback meter and exact cache | Turns down any feature that costs more than it saves; repeated deterministic calls are answered from cache. | Cache hits return at once. |
| T-8997 exams | No runtime cost; it changes how the exam is scored. | None on lanes; intervals stop early only when valid. |
| T-8998 review lenses | Skips a lens that never pays on a class, cutting review spend; the same-family check moves a lens, at no extra cost. | Shorter review where a lens is skipped. |
| T-8999 coupled trains and heartbeat | No model call. One small file write per phase change. | Joint reds are met once instead of bisected; stuck lanes are found directly. |

## Frontier claim: what "smarter than Opus and Fable" can mean here

The claim is about outcome per task, not model IQ. The target: Sampo's first-pass landed rate and escaped-bug rate per task beat one bare frontier session on the same tasks, at equal or lower cost and wall time. It is a hypothesis. Nothing here measures it yet.

**Measured on this project (local models):**
- The 27B model on the LAN box passes 4 of 88 exam scenarios on its own.
- Its act-turn parse rate is 89.1%, against a 95% gate (tool-call JSON breaks).
- A "small-model mode" scored 9 of 129 against 8 of 129 without it: no gain (p = 1.0, no measurable difference).
- A cold first call takes 168 to 235 s, and context grows from 3k to 40k tokens over a lane.
- Today's verifier has a pooled AUC of 0.555 over 590 closes (T-2977): near chance, so it cannot pick candidates yet.
- Over 7 days, review to last accept has a p90 of 65 h; change rounds have a p90 of 9 rounds and fix rounds a p90 of 14 rounds. The source of these three p90 figures is not located; re-verify before citing.

**Published evidence (from the small-model-uplift note, not re-verified here):**
- S*: a 32B model reaches 85.7% on LiveCodeBench against 88.5% for o1, with 16 samples, 2 debug rounds and selection by generated distinguishing tests.
- R2E-Gym: a 32B model goes from 34.4% to 51% Best@26 with hybrid verifiers; either verifier alone plateaus at 42 to 43%. The same table lists Claude-3.7-Sonnet with tools at 62.3%, so this beats only older frontier models. The small-model-uplift note marks this figure as a failed check; re-verify it before citing.
- SWE-Gym: a verifier trained on the agent's own trajectories lifts 20.6% to 32.0% Best@16; LoRA beat full fine-tuning.
- CodeMonkeys: coverage 69.8%, but selection keeps only 57.4%; an ensemble selector reaches 66.2%. Selection, not generation, is the leak.
- Agentless: a fixed localize, repair and validate pipeline reaches 32% on SWE-bench Lite at USD 0.70 per issue.
- Caveats: SWE-bench contamination (the "SWE-Bench Illusion" paper); few cost-matched comparisons; most gains are against 2024 to 25 frontier models.

**How Sampo will measure it:**
1. Per task, log first-pass accept, fix rounds, escaped bugs (red or reverted within the 30-day outcome window), cost per landed task and wall time to landed (`sampo outcomes`).
2. Local side: exam scorecard with contamination flags, a cost-versus-pass front and always-valid intervals (T-8997); shadow lanes judged by a sequential parity test (T-8991).
3. Frontier side: matched pairs, the same tasks run as a Sampo lane and as one bare frontier session. This needs a Claude-model benchmark run, which needs the user's yes first. Until then the claim stays unmeasured and is not reported as a result.
4. A feature ships only when its payback meter (T-8996) is positive on the ledger.

## Folded into existing tasks (logged there, no new task)

- **C11, idle-time local work** goes to T-6735: local work runs only on shadow lanes and idle time, under T-8197's duty cap.
- **C17, safety and provenance** goes to T-6630.
- **C5, difficulty routing**: T-8895 and T-8896 already cover predicted cost and first-pass order.
- **C12, decomposition**: T-8884 covers the fix-round cap and escalation; split coverage is in feature 4.

## Kept in the inbox, not built now

- **C15, training the 27B.** This needs GPU time on the LAN box and a clean ledger (feature 3) first. Captured as T-9022; revisit once feature 3 lands and shadow parity is measured.
- **C18, governance and statistics.** The useful parts (sequential tests, always-valid intervals) are in features 1 and 7.
- **C19, interface and reporting surfaces.** Each feature reports through existing surfaces; no new page.
- **C21, bold bets.** None beats the slate on value per cost today. Captured as T-9023 for the next round.

## Constraints every task carries

- No added wall time on a train's or lane's critical path.
- No model call when candidates agree or there are no findings.
- Local models stay on shadow lanes and idle work, under T-8197's duty cap, until shadow parity and speed match.
- Everything works in both harnesses (the Claude Code plugin and `sampo code` / headless).
- No Claude-model benchmark runs come from the exam work.
- Generated inputs and generated tests run only inside the existing check sandbox. Running model-written code outside it waits for the safety work in T-6630.

## Cluster decisions (all 26: build or skip)

| Cluster | Decision |
|---|---|
| C1 selection and best-of-N | Build: T-8991 |
| C2 diff and spec verifiers | Build: T-8992 |
| C3 ledger-trained verifier | Build: T-8992 |
| C4 ledger label hygiene | Build: T-8993 |
| C5 difficulty routing | Build: already in T-8895 and T-8896 |
| C6 brief enrichment | Build: T-8994 |
| C7 fix-round strategy | Build: T-8994 |
| C8 retrieval and memory | Build: T-8993 |
| C9 local model robustness | Build: T-8995 |
| C10 LAN box serving | Build: T-8995 |
| C11 idle-time local work | Build: in T-6735 |
| C12 decomposition | Build: in T-8884; split coverage in T-8994 |
| C13 cost guard | Build: T-8996 |
| C14 builder liveness | Build: T-8999 |
| C15 training the 27B | Skip now: T-9022 in the inbox |
| C16 exams | Build: T-8997 |
| C17 safety and provenance | Build: in T-6630 |
| C18 governance and statistics | Skip: its useful parts are in T-8991 and T-8997 |
| C19 interface and reporting | Skip: reports go through existing surfaces |
| C20 generic select primitive | Build: T-8991 |
| C21 bold bets | Skip now: T-9023 in the inbox |
| C22 lesson and steer learning | Build: T-8993 |
| C23 review effectiveness | Build: T-8998 |
| C24 train and landing smarts | Build: T-8999 |
| C25 test-time compute control | Build: T-8991 |
| C26 caching and dedup | Build: T-8996 |

The cluster headers below sum to 472 entries, not 444. The surplus comes from ideas filed under more than one cluster (IDs 145, 155, 272 and 302 each appear twice); they are not yet de-duplicated. Ten entries are marked "fragment not found": their idea text could not be re-matched to the ideas file, so they carry no text of their own.

## The full catalogue (444 ideas, 26 clusters)

Each line: title-file line | round | idea title [near task]. Full idea text: state/projects/foreman-4a056f/research/brainstorm-20261130-101713/ideas.md (grep the title).


## C1 Selection / best-of-N for the 27B with distinguishing tests (32)

- 3 | 1|Select between the real lane and its shadow lane with distinguishing tests
- 16 | 1|Select among candidates with a hybrid verifier, not generate more
- 20 | 1|Generate distinguishing tests when two patches disagree
- 55 | 1|Select candidates by nearest past diffs
- 62 | 1|Generate distinguishing tests to select among N cheap drafts
- 91 | 1|Pick between candidates with tests that tell them apart (S*)
- 104 | 1|Generate distinguishing tests when a fix round opens [T-3326]
- 117 | 2|Select by tournament with pairwise comparisons, not single scores
- 118 | 2|Cluster candidates by behaviour and pick the biggest cluster
- 127 | 2|Prune sampled candidates early by sequential halving
- 128 | 2|Fit a pass@N curve per task class and pick N from it
- 130 | 2|Select by consensus among candidates (minimum Bayes risk on diff ASTs)
- 181 | 2|Splice hunks across candidates (patch crossover)
- 187 | 2|Stop best-of-N early when candidates agree
- 223 | 2|Let the LAN model whisper distinguishing tests into a live lane [T-4138]
- 229 | 3|Prefer the smallest passing diff (Occam tie-break)
- 236 | 3|Select among candidates by composition with other in-flight lanes
- 239 | 3|Land the top two candidates on shadow trunks and keep the survivor
- 241 | 3|Sample N candidates in one batched decode, never one after another
- 338 | 4|Run every candidate's own tests against every other candidate (dual-agreement matrix)
- 339 | 4|Judge the delta between two candidates, not each candidate [T-0280]
- 343 | 4|Make selection flake-aware
- 344 | 4|Run a per-task decoy before trusting a pick [T-5674]
- 346 | 4|Gate selection on whether verifiers agree with each other
- 348 | 4|Wild — Wild: let the losing candidate review the winner
- 349 | 4|Wild — Wild: keep the runner-up as a hot spare after landing
- 350 | 4|Wild: run selection as a court record [T-5025]
- 351 | 4|Measure the 27B's oracle pass@16 on the 88 exam scenarios before building any selector
- 352 | 4|Stop sampling when candidates collapse into one behaviour
- 357 | 4|Show failed siblings to the next sample [T-7377]
- 359 | 4|Score local candidates against what the frontier lane already paid for [T-0706]
- 360 | 4|Grow one shared test pool across sampling rounds

## C2 Diff and spec verifiers (26)

- 5 | 1|Gate tests by mutation, not only red-then-green [T-3119]
- 6 | 1|Map each done-when criterion to a test that names it before the builder exits [T-7364]
- 97 | 1|Plant bugs to test the reviewers [T-6178]
- 107 | 1|Wild: an adversarial test twin [T-0697]
- 112 | 2|Hold out a third of each task's acceptance tests from the builder [T-8833]
- 113 | 2|Flag diffs that weaken their own oracle
- 114 | 2|Check the builder's claims against the diff [T-2288]
- 121 | 2|Verify the spec before the build: test two readings of it [T-4868]
- 122 | 2|Diff behaviour outside the blast radius
- 124 | 2|wild — Require proof-carrying patches
- 135 | 2|Generate property-based tests as a second verifier
- 203 | 2|Run differential behaviour checks against trunk on generated inputs
- 206 | 2|Grow a library of verified codemods from landed diffs
- 214 | 2|Detect test-gaming diffs before selection
- 226 | 3|Use rejected first drafts from the ledger as real-bug mutants to validate generated tests
- 238 | 3|Judge UI tasks with a local vision model comparing screenshots to the done-when criteria
- 246 | 3|Check each diff by reverse-spec
- 249 | 3|Majority-vote reproduction tests before the patch exists
- 317 | 3|Gate releases on executing the docs [T-7364]
- 340 | 4|Require diff coverage
- 341 | 4|Ablate hunks
- 342 | 4|Penalise unbriefed public-API changes with a static semantic diff
- 347 | 4|Penalise candidates whose tests weaken trunk's assertions
- 362 | 4|Write an executable Python spec model as a cross-language oracle
- 421 | 4|Mine likely invariants from trunk test runs and flag diffs that break them
- 427 | 4|Add symbolic execution as a verifier for small pure functions

## C3 Ledger-trained verifier / outcome reward model / calibration (23)

- 1 | 1|Train a ledger outcome verifier on the 27B with LoRA [T-2977]
- 2 | 1|Replay the verifier offline against every past fix round before shipping it [T-1058]
- 4 | 1|Combine execution and execution-free verdicts into one calibrated score
- 8 | 1|Measure the reviewer as a verifier against outcome survival [T-5843]
- 12 | 1|Weight verifiers by their track record [T-3362]
- 13 | 1|Retrain the verifier on its own misses [T-3362]
- 17 | 1|Train an outcome reward model from the ledger as a LoRA on the 27B
- 31 | 1|Train a ledger verifier and use it to pick among shadow-lane candidates
- 63 | 1|Train a ledger outcome model to rank candidates and route tasks [T-2437]
- 80 | 1|Pre-screen diffs with a LoRA verifier trained on the ledger
- 88 | 1|Train a ledger verifier and let it pick the winner [T-5824]
- 98 | 1|Ensemble verifiers into one hybrid gate [T-6006]
- 101 | 1|Train a ledger verifier and run it in the select stage
- 115 | 2|Skip the full review only under a conformal error bound
- 116 | 2|Let verifiers abstain and route the unsure cases up
- 119 | 2|Learn the verifier cascade order from cost and precision
- 212 | 2|Label the verifier with outcomes, not reviewer accepts [T-2977]
- 213 | 2|Label only after a survival window [T-8290]
- 215 | 2|Give the verifier an abstain band
- 224 | 2|Run a Goodhart red team against the verifier
- 240 | 3|Make verifiers earn their place by catching what tests missed, then retire them into tests
- 243 | 3|Use the 27B's own log-probs as a free verifier feature [T-0675]
- 323 | 3|Retire the reviewer for any class where tests alone predict outcomes

## C4 Ledger label hygiene and learning infrastructure (26)

- 30 | 1|Normalised site shapes:
- 39 | 1|Shape-hash every change site [T-8059]
- 43 | 1|Counterfactual ledger
- 141 | 2|Turn every reviewed lane into a DPO pair
- 142 | 2|Label escaped bugs with SZZ blame-tracing
- 143 | 2|Attribute each review finding to the hunk, turn and brief line that caused it
- 144 | 2|Clean the ledger's labels before anything learns from them
- 145 | 2|Weight user corrections and drops as gold labels
- 146 | 2|Compile recurring fix diffs into deterministic ast-grep/semgrep rules
- 147 | 2|Run a contextual bandit over brief templates and routing, rewarded by cost per landed task
- 148 | 2|Prune review lenses by ledger yield per file kind [T-0680]
- 149 | 2|Put every learned artifact on a champion/challenger with a temporal holdout
- 255 | 3|Separate harness faults from model faults in every ledger outcome [T-2739]
- 258 | 3|Compile the ledger into one columnar store at land time
- 259 | 3|Version the ledger schema with a written contract and migration tests
- 260 | 3|Gate every learner on label coverage [T-7917]
- 261 | 3|Hash-chain ledger entries and sign them by lane [T-0672]
- 262 | 3|Learn the dormancy hazard per phase and alarm on outliers
- 265 | 3|Estimate each mechanism's effect from natural experiments in the ledger
- 297 | 3|Charge escaped bugs back to the lane that shipped them
- 329 | 3|Version the ledger schema with a migration test [T-2288]
- 367 | 4|Calibrate the exam with item response theory
- 372 | 4|Attribute first-pass changes to Sampo's own commits by changepoint detection [T-1554]
- 374 | 4|Pool ledger estimates hierarchically across task classes and repos
- 375 | 4|Detect flaky tests from ledger reruns and strip them from labels
- 377 | 4|Wild — Wild: relabel failed lanes with hindsight

## C5 Difficulty prediction and routing (13)

- 0 | (fragment not found: tier per decision)
- 18 | 1|Spend compute by difficulty, not uniformly
- 32 | 1|Predict "changes asked" at brief time and spend effort only where the risk is [T-0677]
- 65 | 1|Auto-split tasks whose ledger shape predicts many fix rounds
- 82 | 1|Route by predicted fix rounds, not by a red alone
- 92 | 1|Predict the fix-round tasks and route them up front [T-0713]
- 174 | 2|Learn a stage routing table from the ledger [T-2355]
- 207 | 2|Price risk with calibrated confidence bids [T-0619]
- 244 | 3|Choose revise-vs-resample by predicted difficulty
- 287 | 3|Route leaves by verifiability
- 288 | 3|Size leaves to the ledger's first-pass sweet spot [T-2339]
- 369 | 4|Learn optimal stopping for fix rounds
- 439 | 4|Route at intake by slack

## C6 Brief enrichment, pre-chew and plan-time probes (14)

- 19 | 1|Pre-chew briefs at intake
- 44 | 1|Retrieve accepted diffs as exemplars in the brief [T-0688]
- 45 | 1|Feed past review findings for the touched files into the brief [T-6297]
- 52 | 1|Precompute localisation off the critical path [T-6155]
- 59 | 1|Precompute localization and repro while a task waits in the queue [T-6680]
- 93 | 1|Write past failures into the brief before the build [T-6297]
- 103 | 1|Precompute an Agentless localization for the brief [T-5906]
- 154 | 2|Wild — Wild: Sampo writes its own brief critique before each build, trained on lanes where briefs failed
- 172 | 2|Resolve ambiguity before the build
- 218 | 2|Sharpen ambiguous briefs with two divergent readings
- 354 | 4|Probe the code by running it at plan time [T-6434]
- 355 | 4|Check the plan's assumptions with grep and exec probes before the first edit
- 364 | 4|Let a candidate interrogate its own plan before building [T-4580]
- 387 | 4|Re-validate the brief's cited files by blob hash before the build starts

## C7 Fix-round strategy (10)

- 48 | 1|Carry a structured diagnosis between fix rounds [T-3736]
- 61 | 1|Turn review findings into parallel micro-fixes, not a full fix session
- 68 | 1|Diagnose before escalating
- 173 | 2|Escalate the sub-step, not the lane
- 198 | 2|Make every review finding ship as a failing test [T-6296]
- 202 | 2|Feed runtime traces, not more code, into a fix round [T-3736]
- 227 | 3|Let the builder rebut a review finding with evidence; a cheap arbiter keeps or drops it
- 400 | 4|Rewind to the last green sub-step and re-split, instead of fixing forward
- 402 | 4|Merge identical review findings across lanes into one shared fix leaf
- 424 | 4|Repair the failing hunk only, found by delta debugging

## C8 Retrieval and memory (39)

- 0 | (fragment not found: frozen into the brief)
- 50 | 1|Wire lesson confidence into recall ranking
- 53 | 1|Record a negative memory of failed approaches [T-3687]
- 57 | 1|Exchange lessons across repos by stack card [T-2371]
- 155 | 2|Invalidate stale memory when the code it describes changes
- 156 | 2|Log which retrieved items each lane actually used
- 157 | 2|Ablate context items against outcomes to learn a context policy
- 158 | 2|Persist the 27B's prefilled KV state to disk, keyed by commit and card hash
- 159 | 2|Build an incremental symbol and call graph at land time
- 160 | 2|Retrieve "why it is this way" history for every touched function
- 161 | 2|Record a per-file test-impact map [T-7602]
- 163 | 2|Embed and index memory on the LAN box only
- 164 | 2|Compile per-directory convention cards from recurring review findings
- 165 | 2|Prefetch the reads a lane will predictably need
- 167 | 2|Run a nightly memory exam on the 27B [T-5856]
- 168 | 2|Give each lane a successor letter
- 169 | 2|Fold the dreaming into the context
- 269 | 3|Mine logical coupling from git history into every brief and review
- 270 | 3|Default the builder to skeleton views of files and expand on demand
- 271 | 3|Verify retrieved doc chunks against the live verb registry before they enter a brief
- 272 | 3|Fence durable memory by provenance
- 273 | 3|Retrieve applicable steers per task instead of carrying all of them
- 274 | 3|Treat review precedents as case law
- 275 | 3|Record a context manifest per lane and diff failed lanes against similar landed ones [T-0705]
- 276 | 3|Score localization recall@k nightly against landed diffs
- 277 | 3|Add `sampo recall --why T-xxxx`, a local ledger Q&A for developers
- 278 | 3|Expire memory by code churn, not by age, with a per-record half-life
- 279 | 3|Wild — Wild: retrieve the trajectory, not only the diff
- 281 | 3|Wild — Wild: let a new lane ask the last lane that touched the file
- 380 | 4|Index failure fingerprints to the diffs that fixed them [T-0613]
- 381 | 4|Deduplicate the idea corpus by meaning before every brainstorm [T-2659]
- 382 | 4|Mine retrieval misses from review findings
- 383 | 4|Re-retrieve after the first edit, using the partial diff as the query
- 384 | 4|Retrieve on uncertainty
- 385 | 4|Rerank recall with the 27B at queue time and freeze the result into the brief
- 386 | 4|Detect contradictions inside memory overnight
- 388 | 4|Mine builders' repeated questions into per-repo FAQ cards [T-5887]
- 389 | 4|Store conflict hotspots from train reds and retrieve them at plan time
- 391 | 4|Wild — Wild: retrieve frontier rationales, not just diffs

## C9 Local model robustness (14)

- 9 | 1|Constrain local tool calls with a grammar and validate them by schema [T-4837]
- 15 | 1|Constrain tool-call decoding with a grammar
- 21 | 1|Run the local agent as a fixed pipeline, not a free loop
- 51 | 1|Retrieve correct tool-call exemplars for the local model [T-4838]
- 60 | 1|Replace the local agent loop with grammar-constrained micro-calls
- 89 | 1|Constrain the local model's tool calls by grammar [T-4838]
- 90 | 1|Give the 27B a fixed pipeline instead of an agent loop [T-2732]
- 100 | 1|Constrain the local model's act turns with a grammar [T-6155]
- 139 | 2|Generate edits as AST operations so every sample parses
- 200 | 2|Teach the 27B a compact edit language instead of free-form tool JSON
- 201 | 2|Decode code with type and symbol awareness from the LSP
- 247 | 3|Spend parse-failure compute locally
- 313 | 3|Fill typed holes instead of writing free code
- 370 | 4|Learn deterministic JSON repair rules from the corpus of broken act turns

## C10 LAN box serving (15)

- 22 | 1|Keep the LAN model warm with cached repo prefixes
- 46 | 1|Keep the local model's context fixed-size and its prefix warm
- 77 | 1|Keep the LAN model warm and reuse its prefix cache [T-0676]
- 87 | 1|Use speculative decoding with a tiny draft model on the LAN box
- 94 | 1|Keep the LAN box's context hot
- 158 | 2|Persist the 27B's prefilled KV state to disk, keyed by commit and card hash
- 193 | 2|Charge LAN-box time as a scarce resource with preemption
- 217 | 2|Schedule the LAN model as one preemptive queue
- 219 | 2|Pin and authenticate the LAN endpoint
- 319 | 3|One-command local setup: `sampo local up` [T-4362]
- 321 | 3|Ensemble different model families, not samples of one
- 324 | 3|Degrade cleanly when the LAN model is down [T-0408]
- 325 | 3|Give every local verdict a deadline and drop late ones
- 336 | 3|Wild — Wild: turn every idle LAN machine into a verifier node
- 414 | 4|Inject latency on the LAN model to prove nothing waits on it [T-0401]

## C11 Idle-time local work, never on the critical path (14)

- 14 | 1|Rehearse the review on the LAN box while the lane waits [T-6331]
- 23 | 1|Draft the train-red repair on the LAN box before anyone looks
- 69 | 1|Run an overnight local tournament over the whole deferred queue
- 73 | 1|Review-start wait (42.6 h median): [T-6331]
- 79 | 1|Spend idle review-wait hours on local best-of-N, never on the critical path
- 86 | 1|Night shift
- 96 | 1|Build the next tasks overnight on the local model [T-4837]
- 102 | 1|Use the 65 h review wait for local pre-review [T-6680]
- 105 | 1|Wild — Wild: grow candidate fixes during the wait
- 179 | 2|Speculatively pre-build the next sub-step on the LAN box
- 197 | 2|Wild — Wild: schedule local work by idle GPU and cheap power
- 311 | 3|Keep trunk green with an overnight local bisect-and-quarantine
- 403 | 4|Let the 27B plan overnight while the frontier tier only executes
- 412 | 4|Run local work during usage-limit waits [T-1476]

## C12 Decomposition and orchestration (35)

- 0 | (fragment not found: integration leaf)
- 64 | 1|Shard lane context so no sub-agent sees more than 8k tokens
- 66 | 1|Have the planner emit an interface-and-test contract before builders start
- 71 | 1|Run a debate orchestrator
- 162 | 2|Share a live blackboard across parallel lanes
- 175 | 2|Replay decomposition recipes by task shape [T-0624]
- 176 | 2|Decompose by failing test: one test, one leaf, one small context [T-2918]
- 177 | 2|Use a typed lane blackboard instead of a transcript handoff
- 178 | 2|Order sub-commits so each slice can land alone [T-6376]
- 180 | 2|Decompose until the 27B can solve it [T-3855]
- 182 | 2|Auction sub-steps between agents bidding cost × predicted success
- 183 | 2|Self-play alternative splits of past tasks overnight
- 199 | 2|Use the frontier model as the architect and the local model as the hands [T-3933]
- 266 | 3|Simulate the scheduler from ledger arrivals before changing it [T-0691]
- 282 | 3|Turn the lead into a state machine and call the model only on exceptions [T-5613]
- 283 | 3|Check that a split covers its parent before any leaf starts [T-2914]
- 284 | 3|Partition leaves by write set and refuse overlapping splits
- 289 | 3|Deduplicate leaves shared across queued tasks
- 290 | 3|Give each leaf a least-privilege tool set and path allowlist
- 292 | 3|Render the task DAG live in the web UI [T-3810]
- 293 | 3|Document the orchestration contract in one page [T-2964]
- 294 | 3|Simulate the queue before choosing concurrency (wild)
- 295 | 3|Run a shadow lead on the 27B and hand it the classes it agrees on (wild)
- 296 | 3|Let a leaf that won't converge recurse into its own sub-run (wild)
- 393 | 4|Schedule leaves by critical-path slack, not by task
- 394 | 4|Fork on context growth instead of growing the transcript [T-2893]
- 395 | 4|Validate a batch's decomposition before any builder starts
- 396 | 4|Model-check the lane state machine for states with no exit [T-8207]
- 398 | 4|Give each DAG a budget envelope that leaves draw from and refund
- 399 | 4|Measure contract drift and re-plan when it fires [T-7119]
- 401 | 4|Make integration its own leaf with its own oracle
- 404 | 4|Run long-lived file stewards on the 27B [T-0575]
- 405 | 4|Let the orchestrator replay its own week under alternative policies

## C13 Cost guard (37)

- 0 | (fragment not found: stage budget)
- 54 | 1|Audit the context budget against what turns actually use [T-6125]
- 75 | 1|Gate every intelligence idea on cost per landed task [T-0697]
- 76 | 1|Split lane time into phases and charge each one [T-3338]
- 84 | 1|Guard hook and start paths with a bench budget [T-7325]
- 184 | 2|Give every intelligence feature a payback meter that switches it off when it loses money
- 185 | 2|Keep a permanent feature-off holdout arm [T-4297]
- 186 | 2|Protect prompt-cache hit rate when briefs get richer
- 189 | 2|Route non-urgent Claude calls through the batch API
- 190 | 2|Run only the tests a candidate touches in verifier loops [T-7360]
- 191 | 2|Cap output tokens per call type from observed useful length
- 192 | 2|Add stage latency SLOs to the gate, not only hook benches [T-5935]
- 194 | 2|Bisect cost regressions across Sampo's own commits [T-7903]
- 195 | 2|Wild — Wild: let tasks bid for model tiers from a weekly budget
- 299 | 3|Kill runaway lanes on burn rate, live
- 300 | 3|Lint the critical path structurally, not only by bench
- 301 | 3|Print a token delta on every prompt or card change [T-3753]
- 302 | 3|Cache exact model responses by input hash [T-1395]
- 303 | 3|Keep shadow lanes out of real-lane slots [T-7834]
- 304 | 3|Pre-register a kill criterion and budget for every intelligence experiment
- 305 | 3|Report the exam as a Pareto front of pass, dollars and minutes
- 306 | 3|Count wasted spend by exit cause [T-6689]
- 307 | 3|Price every mission before it runs (wild) [T-2409]
- 308 | 3|Show a meta-tax meter
- 309 | 3|Auto-write a cost post-mortem for every 3×-envelope task (wild)
- 406 | 4|Price local compute honestly in cost per landed task [T-5385]
- 407 | 4|Price wall-time inside the cost function, at zero on the review wait
- 408 | 4|Gate mechanisms on the p90 of cost, not the mean
- 409 | 4|Enforce the one-tenth target as a live SLO
- 410 | 4|Escrow a budget per task at brief time [T-8463]
- 411 | 4|Hand off to a fresh session at the context knee [T-3856]
- 413 | 4|Gate `fm ship` on a Haiku cost canary
- 415 | 4|Meter tokens spent on Sampo's own scaffolding per turn [T-4177]
- 416 | 4|Record a per-stage time budget and alarm on drift [T-3365]
- 417 | 4|wild — Prompt diet
- 418 | 4|wild — Report a "cost weather" forecast before each mission
- 419 | 4|wild — Give mechanisms a carbon-and-dollar budget the user sets once

## C14 Builder liveness and salvage (8)

- 28 | 1|The 381 unreturned reports:
- 34 | 1|Record builder exit cause and committed-but-green state [T-6241]
- 49 | 1|Checkpoint the lane scratchpad so dead builders resume [T-7797]
- 72 | 1|Checkpoint every sub-step as a commit so lane death loses at most one step
- 83 | 1|Salvage committed work from unreturned builders
- 291 | 3|Detect lane death with a per-lane heartbeat, not the lead
- 365 | 4|381 unreturned reports, how many had committed green work? [T-7864]
- 366 | 4|Train reds that pass on a fresh rebase.

## C15 Training the 27B (16)

- 0 | (fragment not found: Distil only)
- 24 | 1|Replay failed lanes overnight to mint lessons (wild) [T-0685]
- 25 | 1|Self-improve by expert iteration on your own wins (wild)
- 38 | 1|Mine fix-round diffs as the 27B's tool-call training data
- 41 | 1|Distil the ledger into a repo-specific "house critic" model (wild)
- 42 | 1|Reinforcement learning on the 27B using ledger outcomes as reward, run overnight (wild)
- 56 | 1|Let the LAN model dream overnight into a per-repo LoRA
- 70 | 1|Replay landed tasks as a self-curriculum for the ORM and the decomposer
- 106 | 1|Wild — Wild: nightly self-distillation on the LAN box
- 146 | 2|Compile recurring fix diffs into deterministic ast-grep/semgrep rules
- 204 | 2|Serve a bouquet of hot-swapped LoRAs on one base
- 253 | 3|Train the 27B for minutes on the touched module before hard tasks [T-6322]
- 280 | 3|Wild — Wild: decide per fact whether it lives in weights or in retrieval
- 376 | 4|Distil landed frontier-model trajectories into the 27B actor [T-2995]
- 390 | 4|Wild — Wild: run a kNN-LM over the repo's own tokens for the 27B
- 429 | 4|Distil from the frontier only where the 27B is unsure (active learning)

## C16 Exams and evaluation (20)

- 0 | (fragment not found: bake-off)
- 11 | 1|Run a nightly breaker on the 27B against accepted diffs [T-7297]
- 26 | 1|Mutate landed commits into an endless exam (wild)
- 36 | 1|Replay harness: re-run past decisions against cheaper models [T-0688]
- 37 | 1|Build an exam from real ledger failures [T-5656]
- 85 | 1|Run a cost-matched exam
- 95 | 1|Turn the ledger into Sampo's own gym
- 99 | 1|Match a bare frontier session in a public scorecard
- 108 | 1|Build a cost-matched, post-cutoff exam arm
- 152 | 2|Wild — Wild: replay the project's whole history as an intelligence curve
- 208 | 2|Practise on other people's post-cutoff commits
- 225 | 2|Run a time-split exam on Sampo's own history [T-4083]
- 305 | 3|Report the exam as a Pareto front of pass, dollars and minutes
- 328 | 3|Check the exam set against the training set for contamination [T-8230]
- 335 | 3|Wild — Wild: a nightly fire drill for the intelligence stack
- 368 | 4|Promote the 27B per task class by sequential test on shadow parity
- 379 | 4|Wild — Wild: an Elo ladder of Sampo versions playing past tasks
- 392 | 4|Wild — Wild: a "memory diet" day that runs one lane class with memory off
- 425 | 4|Cold-start the verifier for new repos from public review data [T-8057]
- 426 | 4|Bake off local models per stage, with a mixture-of-experts model for act turns

## C17 Safety and provenance (8)

- 110 | 1|Redact and fence the training corpus
- 232 | 3|Run every candidate and generated test in a no-network sandbox [T-3222]
- 233 | 3|Plant prompt-injection canaries against every model verifier
- 272 | 3|Fence durable memory by provenance
- 315 | 3|Sandbox every local-model lane in a no-network microVM with capability tokens
- 316 | 3|Attach a signed provenance record to every landed diff [T-2288]
- 326 | 3|Sandbox every test the local model writes [T-5886]
- 327 | 3|Scan the training corpus for injected instructions before any LoRA

## C18 Governance and statistics (12)

- 0 | (fragment not found: drift replay)
- 155 | 2|Invalidate stale memory when the code it describes changes
- 216 | 2|Pin model fingerprints on every local verdict [T-2880]
- 298 | 3|Evaluate routing and verifier policies offline before turning them on
- 304 | 3|Pre-register a kill criterion and budget for every intelligence experiment
- 353 | 4|Turn open decisions into scored choices [T-2610]
- 433 | 4|Compile steers into hard constraints over every learned policy
- 434 | 4|Requalify everything when the LAN model changes [T-6061]
- 435 | 4|Invalidate night-shift candidates when the brief, steers or trunk base move
- 437 | 4|Stop A/B tests early with always-valid statistics
- 438 | 4|Show sample size and intervals on every intelligence number in the web UI
- 440 | 4|Attribute failures to drift by replaying at the original base

## C19 Interface and reporting surfaces (27)

- 0 | (fragment not found: tier inline)
- 109 | 1|Show the first-pass scoreboard in the web UI [T-0187]
- 123 | 2|Show a verifier reliability page in the web UI [T-0277]
- 140 | 2|Show the live selection race in the web UI
- 150 | 2|Add a "What Sampo learned this week" page to the web UI
- 166 | 2|Show a memory browser in the web UI [T-1521]
- 196 | 2|Wild: print a receipt for every landed task [T-5866]
- 211 | 2|Publish a "first-pass weather report" per repo [T-6813]
- 220 | 2|Show a selection receipt on each landed task [T-5591]
- 221 | 2|Build a mechanism ROI board with auto-retire
- 222 | 2|Send a morning digest of the night shift [T-0236]
- 237 | 3|Send the user an A-or-B choice on their phone when verifiers deadlock [T-2338]
- 251 | 3|Report "compute receipts" per stage in `sampo select`
- 263 | 3|Add `sampo why T-NNNN`: one lane's story from the ledger [T-0674]
- 264 | 3|Answer ledger questions in plain words with the 27B writing SQL
- 267 | 3|Let the ledger write Sampo's own failure museum [T-0676]
- 268 | 3|Push a one-line daily ledger pulse to the phone
- 292 | 3|Render the task DAG live in the web UI [T-3810]
- 308 | 3|Show a meta-tax meter
- 318 | 3|Approve the night shift from a phone [T-2916]
- 331 | 3|Generate a docs page per mechanism from the ROI board [T-3733]
- 333 | 3|Send an optional async nudge to the phone when the verifier abstains
- 334 | 3|Show "intelligence on this lane" in the web UI's lane view [T-5687]
- 432 | 4|Cluster brainstorm ideas into mechanism families before the checklist page
- 436 | 4|Report intelligence reach per harness [T-6106]
- 441 | 4|Show which model tier made each decision, inline [T-2894]
- 442 | 4|Wild — Wild: a confused-user persona that walks the web UI every night

## C20 Generic select/verify primitive (6)

- 111 | 1|Expose selection as a harness-agnostic `sampo select`
- 234 | 3|Give all verifiers one verdict schema and one `sampo verify --explain`
- 235 | 3|Auto-generate a verifier card per verifier [T-6515]
- 312 | 3|Collapse every intelligence mechanism into one generate → verify → select primitive with one budget knob
- 330 | 3|One knob
- 332 | 3|Serve selection and verification as an MCP server on the LAN model

## C21 Bold bets (19)

- 0 | (fragment not found: for a 27B)
- 27 | 1|Debate between two local samples before a review verdict (wild)
- 124 | 2|wild — Require proof-carrying patches
- 125 | 2|wild — Predict reverts by replaying a candidate onto future trunk
- 126 | 2|wild — Run a verifier market
- 129 | 2|Sample plans cheaply, then execute only the best one [T-7035]
- 153 | 2|Wild — Wild: federate ledgers across repos by sharing rules and LoRA deltas, never code
- 209 | 2|Federate the house critic across consenting Sampo installs
- 210 | 2|Let the 27B rewrite Sampo's own prompts by tournament [T-3122]
- 254 | 3|Run a "thinking auction" between candidates mid-decode
- 320 | 3|Pool every idle GPU on the LAN into a work-stealing swarm
- 322 | 3|Let Sampo bet against itself on the public scoreboard
- 378 | 4|Wild: train a ledger world model and plan briefs against it [T-4223]
- 420 | 4|Rewrite the repo so a 27B can work in it
- 422 | 4|Replay recorded real usage against every candidate [T-2869]
- 423 | 4|Compile tasks to a plan IR and choose stages with a cost model [T-7035]
- 430 | 4|Gate every commit, human or agent, on a legibility score
- 431 | 4|Let the LAN model rewrite modules clean-room overnight and keep only smaller equivalents

## C22 Lesson and steer learning (11)

- 0 | (fragment not found: user edits)
- 35 | 1|Calibrate lesson confidence from outcomes [T-3737]
- 145 | 2|Weight user corrections and drops as gold labels
- 151 | 2|Learn the user's build/skip taste from checklist marks [T-5344]
- 205 | 2|Have the 27B watch live builder turns and interrupt only on high confidence [T-3737]
- 257 | 3|Fit turn and time budgets per task shape from the ledger [T-3737]
- 273 | 3|Retrieve applicable steers per task instead of carrying all of them
- 337 | 3|Wild: a steer predictor trained on the user's 90+ steers [T-4662]
- 428 | 4|Treat the user's own later edits to Sampo's code as labels [T-5889]
- 443 | 4|Wild — Wild: steer fuzzing
- 444 | 4|Wild — Wild: let Sampo grade its own brainstorms against what the user actually asked next

## C23 Review effectiveness (14)

- 7 | 1|Pre-check the top 20 change-request classes with Haiku before review [T-0068]
- 29 | 1|Haiku agreement on 200 lead decisions: [T-6308]
- 33 | 1|Mine reviewer findings into pre-flight checks
- 58 | 1|Lead model vs Haiku agreement: [T-6308]
- 67 | 1|Measure Haiku agreement on sampled lead decisions and demote where it agrees
- 148 | 2|Prune review lenses by ledger yield per file kind [T-0680]
- 170 | 2|Make the builder emit claims, and verify each claim in parallel [T-5791]
- 171 | 2|Triage review findings by kind and dispatch each kind to a different specialist
- 188 | 2|Re-review only the delta after round one [T-6303]
- 228 | 3|Ask for every review twice, with hunks in a different order
- 256 | 3|Charge late review findings to the reviewer [T-8028]
- 314 | 3|Stream review over committed sub-steps while the builder is still working [T-8697]
- 371 | 4|Measure same-family self-preference between builder and reviewer
- 373 | 4|Pick which lanes get the expensive full review by active learning

## C24 Train and landing smarts (7)

- 40 | 1|Predict train reds before landing [T-6322]
- 269 | 3|Mine logical coupling from git history into every brief and review
- 285 | 3|Bisect train reds by leaf, not by commit [T-8390]
- 286 | 3|Peel the failing item out of a batch and land the rest [T-5806]
- 310 | 3|Land low-risk classes optimistically behind an automatic revert fence
- 397 | 4|Co-schedule lanes by logical coupling to cut train reds

## C25 Test-time compute control (19)

- 10 | 1|Escalate the model only when cheap verifiers disagree [T-2291]
- 120 | 2|Score each act turn with a step verifier and prune early
- 131 | 2|Branch only at uncertain tokens
- 132 | 2|Cap or extend the 27B's thinking budget per step [T-6107]
- 133 | 2|Ground every self-critique in execution output [T-0276]
- 134 | 2|Typecheck or lint each edit before the next turn [T-3181]
- 136 | 2|Diversify samples by varying the brief, not the temperature [T-3010]
- 137 | 2|Run tree search over edits with test-scored nodes, off the critical path
- 138 | 2|Bank unused LAN-box hours as compute credit for the hardest tasks
- 230 | 3|Fork every candidate from one built worktree snapshot [T-0063]
- 242 | 3|Fork the trajectory at the first edit, not at the start [T-6358]
- 248 | 3|Learn decoding settings per stage from the ledger
- 250 | 3|Halt a candidate when its step verifier and its log-probs both collapse
- 252 | 3|Evolve candidates for tasks with a numeric fitness [T-1435]
- 345 | 4|Stop running verifiers when no outcome could change the pick (value of information) [T-4170]
- 356 | 4|Water-fill LAN-box compute across the whole queue by marginal gain
- 358 | 4|Draft at low precision, verify at high precision [T-0676]
- 361 | 4|Contrastive decoding against a tiny sibling model
- 363 | 4|Learn a test-time-compute controller from shadow-lane traces

## C26 Caching and dedup of model calls (7)

- 47 | 1|Deduplicate repeated tool reads with an output hash [T-6064]
- 74 | 1|Repeat reads (19,273 lead turns): [T-6311]
- 78 | 1|Compact lane context with a rolling summary [T-6310]
- 81 | 1|Cache tool reads by content hash within a session [T-6310]
- 231 | 3|Cache verdicts by (normalised diff hash, test hash, verifier fingerprint)
- 245 | 3|Memoize test outcomes across candidates by touched-file hash
- 302 | 3|Cache exact model responses by input hash [T-1395]

## Unassigned (0)



## Added by the lead: what the pack cannot know (T-8878)

**The user's words (verbatim):** "and also super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example"

**How to read "smarter than frontier models".** A 27B model will not out-reason a frontier model call for call. What can be beaten is the *system*: Sampo's outcome per task (right first time, landed, no escaped bug) against one bare frontier session doing the same task, at equal or lower cost and wall time. Every idea must say which outcome it moves, by how much it plausibly moves it (cite the evidence), what it costs in tokens and seconds, and how Sampo would measure it (the exam's scenarios, shadow lanes, the ledger).

**Measured so far on this project (do not re-propose what already failed without saying what is different):**
- The 27B model on the LAN box passes 4 of 88 exam scenarios on its own.
- Its act-turn parse rate is 89.1% against a 95% gate (tool-call JSON breaks).
- A "small-model mode" (shorter prompts, stricter formats) scored 9/129 against 8/129 without it: no gain.
- A cold first call takes 168 to 235 s; the context grows from 3k to 40k tokens over a lane, so every turn gets slower.
- Local models are off the lane critical path (too slow here); they run only as shadow lanes, measured for parity. Local inference on this machine is never allowed at 100%; the LAN box comes first.
- Throughput, measured over 7 days: lanes that land take a median 1.2 h from builder done to trunk, but review to last accept has a p90 of 65 h, change rounds have a p90 of 9 rounds and fix rounds a p90 of 14 rounds (source not located; re-verify). Quality lost at the first pass is the biggest cost and time sink: each fix round is a full builder session plus a review.

**Published levers (from the note small-model-uplift-20261130):**
- S* (test-time scaling for code): a 32B model reaches 85.7% on LiveCodeBench against 88.5% for o1, with 16 samples and 2 debug rounds, selection by generated distinguishing tests.
- R2E-Gym: 32B goes from 34.4% to 51% Best@26 with hybrid verifiers (execution-based plus execution-free); either verifier alone plateaus at 42-43%. Its table lists Claude-3.7-Sonnet with tools at 62.3%; the figure is marked a failed check in the source note, so re-verify before citing.
- DeepSWE-Preview (Qwen3-32B with reinforcement learning on real repos): 42.2% pass@1, and 59% with hybrid test-time scaling (Best@16).
- SWE-Gym: a verifier (outcome reward model) trained on the agent's own trajectories lifts 20.6% to 32.0% Best@16 (oracle 42.8%); LoRA beat full fine-tuning.
- CodeMonkeys: coverage 69.8% but selection keeps only 57.4%: selection, not generation, loses 12 points. An ensemble selector reached 66.2%.
- SWE-Search (tree search over edits): +23% relative.
- Agentless (fixed localize, repair, validate pipeline, no free agent loop): 32% on SWE-bench Lite at USD 0.70 per issue.
- Against: SWE-bench contamination and memorization (the "SWE-Bench Illusion" paper); almost no cost-matched comparisons; most gains are against 2024-25 frontier models.

**Sampo's assets an idea can build on:**
- A ledger of every lane: builder sessions, reviews, change requests, fix rounds, accepts, train reds, landed or not. That is a labelled corpus of trajectories with outcomes (accepted first time vs changes asked vs red train vs reverted), on this repo and others.
- Tests on every task (test-first, `sampo task prove` red then green), five-lens reviews (fm-reviewer), an exam of 88 scenarios, shadow lanes that run a local model beside the real lane.
- Calling cards (small prompts a cheap model can run), stack cards (`sampo lib`), research notes, recall of past briefs and decisions.
- Routing today: Haiku first, Sonnet after a red, Opus only for art and UI.

**Constraints every idea must respect:**
- Cost: Sampo's goal is one tenth of plain Claude Code's cost per task. No idea may raise cost per landed task; tokens spent on verification must be paid back by fewer fix rounds.
- Speed: nothing new on a hook path or a builder's start; no full test suite per train; no slow local call on the critical path.
- Generality: works in any repo and language, in the Claude Code plugin and in headless `sampo run` / `sampo code` alike.
- No benchmark runs on Claude models without the user's yes; local and Haiku runs are fine.
- Public text names models by family and size only.

**What the lenses should produce:** concrete mechanisms, each with where it plugs into Sampo (which verb or stage: brief, build, review, fix, select, land), the outcome it moves, the evidence, the cost math, and the cheapest experiment that would kill it.
