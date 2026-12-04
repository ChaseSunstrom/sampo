# Brainstorm — lens: capability map

Capability map lens: best-in-class tools in this space include Cursor/Continue (codebase indexing with embed+rerank), Aider (repo map), Sourcegraph Cody (hybrid retrieval), LangSmith/Braintrust (eval-gated prompts, judge calibration), DSPy (prompt optimization against a metric), RouteLLM/Martian (cascade routing), Greptile (PR review against codebase history), Percy/Chromatic (visual regression), and Semgrep/CodeQL (rule mining). Items below are ones the pack does not already show.

- **Index failure signatures with their fixes** — FEATURE — value 5 — effort M — risk low — category: diagnosis
  Why: red tests are triaged from scratch each time; the run-cache and closed briefs already hold (failure, fix commit) pairs. assumption: failure logs are retained in the run-cache.
  Done when: on 20 held-out past reds, the correct prior fix ranks in the top 3 for ≥50%, measured by a replay bench.

- **Add a Greptile-style diff reviewer against the user's past corrections** — FEATURE — value 5 — effort M — risk med — category: pre-ship review
  Why: the user keeps saying "I shouldn't need to say that" (UI gap, CPU regression). Retrieve the 5 nearest past steers per diff chunk and have a local judge check each.
  Done when: replaying the empty-grid-slot and CPU-regression incidents, the reviewer flags both before the close, with a precision figure printed.

- **Calibrate every LLM judge against held-out verdicts before it may gate** — FEATURE — value 4 — effort S — risk low — category: eval
  Why: second reads, reviewers and critics gate work, but the pack shows no agreement figure for any of them.
  Done when: `sampo louhi` prints per-judge agreement and Cohen's kappa, and an uncalibrated judge is advisory-only.

- **Add Aider-style repo map ranked by the task's embedding** — FEATURE — value 4 — effort M — risk low — category: context
  Why: the 10 KB hook budget is spent by per-source quotas; a task-conditioned symbol map would fill it by relevance. assumption: no ranked map exists today.
  Done when: for 30 closed tasks, the files the diff touched appear in the map's top 10 at a higher rate than under lexical ranking.

- **Optimize Sampo's own prompts with a DSPy-style loop against the exam metric** — FEATURE — value 4 — effort L — risk med — category: prompt optimization
  Why: Smith, second and reviewer prompts are hand-tuned while exams already provide a metric and free local compute.
  Done when: one prompt (the reviewer's) is tuned and beats its hand-written baseline on held-out cases by a stated margin.

- **Route by measured per-purpose score with RouteLLM-style cascade thresholds** — FEATURE — value 4 — effort M — risk low — category: routing
  Why: T-3750 added purposes tags, but routing is by declaration, not by observed score per job class.
  Done when: `for_purpose` consults a score table fed by exam results, and a job class switches model when another beats it by a margin.

- **Pixel-diff plus layout-lint visual regression for every UI change** — FEATURE — value 4 — effort M — risk low — category: visual QA
  Why: T-3755 captured the UI QA gate; Percy/Chromatic-style baselines catch empty slots deterministically before any VLM runs.
  Done when: the empty-TESTS-slot case fails the gate with no model involved.

- **Mine mechanical rules from steers, Semgrep-style** — FEATURE — value 3 — effort M — risk med — category: rule mining
  Why: steers become prose rules; many (empty grid slot, CPU budget) are checkable by a script. assumption: a fraction are mechanizable.
  Done when: five steers each have a generated script that fails on their original violation and passes on the fix.

- **Semantic merge-conflict resolver with a verify stage** — FEATURE — value 3 — effort L — risk med — category: merge
  Why: lanes merge in mission order and many parallel lanes touch shared files; resolution is retrieve, propose locally, run affected tests.
  Done when: on 10 replayed past conflicts, the resolver's output passes the same tests as the human merge in ≥6.

- **Track critic precision and auto-demote critics that cry wolf** — CLEAN — value 3 — effort S — risk low — category: eval
  Why: assumption: stacking critics adds noise; no per-critic hit rate exists.
  Done when: each critic shows its fire count and user-overturn rate, and one below threshold drops to advisory.

- **wild — Spend idle GPU hours red-teaming Sampo's own ceilings** — FEATURE — value 4 — effort M — risk low — category: self-test
  Why: wild; the RTX box idles overnight, and the lexical ceilings never fire because nothing probes them.
  Done when: the morning card lists queries where lexical missed and semantic found, from paraphrases generated overnight.

- **wild — Build a user-voice twin from the user's message history as a standing reviewer** — FEATURE — value 4 — effort L — risk high — category: pre-ship review
  Why: wild; the user's complaints share one shape, so a retrieval-conditioned persona could pre-say them. Needs an off switch and a local-only guarantee.
  Done when: on held-out past tasks it predicts the user's actual correction at a measured rate above chance.

- **wild — Self-upgrade pipeline: when a ceiling's measure binds, file and run the upgrade as a gated task** — FEATURE — value 5 — effort L — risk med — category: meta
  Why: wild; the user's meta-miss (item 4). Ponytail notes become registered probes feeding the drive.
  Done when: a synthetic bound ceiling produces a task whose merge is gated by the full suite.

- **Add a semantic response cache for deterministic local calls** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: repeated classifier and judge calls on near-identical inputs spend GPU time and CPU. assumption: repeats are common.
  Done when: hit rate is logged, and cached answers match fresh ones on a sampled audit ≥98%.

Next question: Which of the user's past "I shouldn't have to say that" moments could a deterministic script, with no model, have caught?
Next question: What is the measured synonym-miss rate of today's lexical lookups on real past queries, so the retrieval upgrade's value is known before it is built?
