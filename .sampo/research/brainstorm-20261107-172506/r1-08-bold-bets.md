# Brainstorm — lens: bold bets

- **Ceiling Ledger: scan every "if X starts to matter" and attach a live measure** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the pack names ponytail notes in recall.py, which.py, callcards.rank and capture's duplicate check, and "nothing measures whether those ceilings bind." The user's complaint is that upgrades wait for them to ask.
  Done when: `sampo ceilings` lists every ponytail/"if … matter" comment with a metric, current value, threshold and status, and a test fails when a comment has no measure.

- **Hybrid retrieve-then-rerank behind one `lookup()` seam** — FEATURE — value 5 — effort M — risk med — category: retrieval
  Why: recall, which, lib cards, find --rank and the "Solved before" hints are all lexical; embedders are already installed (bge-m3, qwen3-embedding:8b). Only three call sites use vectors.
  Done when: all five lookups call one function (BM25 → embed top-50 → rerank → top-k), and a fixed eval of paraphrased queries shows recall@3 at least 15 points above BM25 alone. With Ollama off it returns the BM25 result unchanged.

- **Pre-show critic cascade: cheap local critics run before any output reaches the user** — FEATURE — value 5 — effort L — risk med — category: feed-forward quality
  Why: the UI flaw (the empty grid slot) and the CPU regression were both found by the user. The model layer exists but nothing runs before showing.
  Done when: a diff touching UI or hooks triggers a screenshot critic and a latency check, and a replay of the 2026-11-07 empty-slot case is blocked before the user sees it.

- **Steer-to-rubric compiler: every stored steer becomes a runnable pre-close check** — FEATURE — value 5 — effort M — risk low — category: feed-forward quality
  Why: the standing rules say every steer becomes a rule and an automatic check, but the user still had to say "I shouldn't need to say stuff like that." Retrieval over steers at plan time would catch recurrences.
  Done when: at task start, the top-k steers relevant to the diff are retrieved and scored against the result by a local model, and a held-out set of past re-asks is flagged at least 70% of the time.

- **Confidence cascade for every decider: 0.6B → kNN → 9B → frontier, escalating only on low margin** — PERFORMANCE — value 4 — effort M — risk low — category: cascade
  Why: frontier tokens are scarce and local compute is free; intake type and tier, reviewer lens and test selection are all classification-shaped.
  Done when: a bench shows at least 60% of decisions resolved at stages 1–2 with accuracy within 2 points of the all-frontier arm, and the escalation rate is printed.

- **Rerank-then-classify intake: classify with the 7 nearest closed briefs and their outcomes as context** — FEATURE — value 4 — effort S — risk low — category: classifier
  Why: Louhi's retrieval decider already uses k=7 votes while the classifier works without neighbors. The combination is untested.
  Done when: `sampo louhi models` reports a retrieval-augmented classifier arm against the plain one on the same held-out briefs.

- **Inbox dedupe and cluster at capture time (325 items)** — FEATURE — value 4 — effort S — risk low — category: dedupe
  Why: capture's duplicate check is lexical, and the "Later from T-0760" tasks bundle dozens of ideas.
  Done when: capturing a paraphrase of an open item links it instead of filing it, and a clustering report of the existing inbox finds at least 20 merge candidates for review.

- **Per-turn context packer: rerank candidate notes to fill the 10 KB hook budget by predicted usefulness** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: the hook budget is fixed, and lexical injection wastes bytes on near-misses.
  Done when: at equal bytes, a replay of past turns shows the packer includes the lesson the session later cited more often than the BM25 packer does, and hook p95 latency does not regress in `bench_hooks.py`.

- **Pre-mortem pass on every plan: a local model lists the 3 likeliest user corrections** — FEATURE — value 4 — effort M — risk med — category: feed-forward quality
  Why: the user's complaints are predictable in hindsight (UI layout, CPU, retrieval). Past steers plus the plan make a cheap prompt.
  Done when: the plan carries a "likely pushback" section, and on replayed historical plans at least 1 of the 3 predictions matches the real later steer in 40% of cases.

- **Failure-signature index: embed every red test log and fix commit so a new red retrieves its past fix** — FEATURE — value 3 — effort M — risk low — category: diagnosis
  Why: many flake and baseline-red tasks were dropped as "green on HEAD" (T-3436, T-1101), which suggests repeated diagnosis work.
  Done when: a red log returns the top-3 past fixes, and recall@3 is measured on closed fix tasks.

- **wild: Dream lane that replays yesterday's closes against the current models and files the regrets** — FEATURE — value 4 — effort L — risk med — category: overnight
  Why: assumption: local models are free and idle overnight, and the replay needs only the ledger.
  Done when: the morning card lists closes where a local critic panel would have objected, with the objection quoted.

- **wild: Reference-image critic: screenshot vs design reference scored by a local vision model, gating UI tasks** — FEATURE — value 4 — effort L — risk high — category: visual QA
  Why: the user steered the Board toward "the reference board look" and had to point out layout flaws. Assumption: a local vision model is usable on this GPU.
  Done when: a deliberately broken Board render with an empty slot fails the critic, and the correct render passes.

- **wild: Ceiling forecaster that upgrades itself: when a ceiling's measure binds, it files and runs the upgrade as a gated task** — FEATURE — value 5 — effort L — risk high — category: self-improvement
  Why: the user's meta-complaint is that upgrades only come after they ask. This completes the Ceiling Ledger.
  Done when: a simulated binding ceiling (synonym misses over the threshold) produces a task, a branch with the embedding change, and a before/after eval, without a human prompt.

- **wild: A user-voice twin that reviews the diff using only the user's past messages as its rubric, with an off switch** — FEATURE — value 4 — effort M — risk med — category: feed-forward quality
  Why: "I shouldn't need to say stuff like that" is a direct request. Assumption: the 325-item history is enough to build a rubric.
  Done when: on 20 held-out past corrections the twin flags the flaw before it ships in at least 12 cases, and abstains when its confidence is low.

Next question: Which of the five lexical lookups has the highest paraphrase-miss rate today, measured from real recall queries, and so should get the embedding upgrade first?
Next question: What is the cheapest local critic (model, prompt, latency) that blocks the user's last three named misses without blocking a clean close?
