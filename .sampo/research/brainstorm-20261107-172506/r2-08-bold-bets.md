# Brainstorm — lens: bold bets

- **Build the Pre-Show Gauntlet: every user-facing output passes a local critic panel before it is shown** — FEATURE — value 5 — effort L — risk med — category: feed-forward quality
  Why: the user said "I shouldn't even need to say stuff like that" (UI layout flaw) and wants quality "without needing failures/feedback first". Nothing runs between "generated" and "shown" today. Local models are free, so a panel of cheap critics (layout lint, steer rubric, reference compare, diff-vs-intent) can run on every close.
  Done when: a UI task with a planted empty grid slot is blocked at close by the gauntlet with a named critic and quoted evidence, and the same task with the slot filled passes with the critic list printed.

- **Compile every stored steer into a runnable pre-close check, automatically, in the same turn it's stored** — FEATURE — value 5 — effort M — risk low — category: steer enforcement
  Why: the standing rules list shows ~60 steers, but the user's recent complaints (UI flaw, CPU regression) recurred because steers were prose, not checks. The pack says `fm decide --check` exists but is manual. Assumption: most steers are checkable with a regex, a measurement or a rubric question put to a local model.
  Done when: storing a new steer yields a check (script, metric or rubric prompt) with a red/green fixture, and `sampo doctor` lists steers lacking one.

- **Replace lexical recall with a single `lookup()` seam: embed at write time, hybrid retrieve, rerank, shadow-compared against BM25** — FEATURE — value 5 — effort L — risk med — category: retrieval
  Why: ponytail notes in recall, which, callcards, lib cards, find --rank and capture dedupe all name embeddings as the upgrade; bge-m3 is installed; T-3761 captured it. Shadow mode logs disagreements on real queries so the switch is evidence-driven. Falls back to BM25 without Ollama.
  Done when: a replay bench over closed-task queries reports recall@5 for BM25, dense, and hybrid+rerank, and the default flips only where the hybrid wins by a set margin; with Ollama stopped, all callers return BM25 results with the same shape.

- **Auto-fire the ceilings: scan source for "if X starts to matter" notes, attach a measure, and open a gated upgrade task when it binds** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the user's complaint is that upgrades wait for them; the ponytail comments are an unmeasured backlog ("none has ever fired").
  Done when: `sampo ceilings` lists every note with a measure and current reading, and a synthetic binding (injected synonym-miss queries) files a task automatically.

- **Retrieval-augmented intake classifier with calibrated abstain and a cascade (kNN → 4B → 9B → frontier)** — FEATURE — value 4 — effort M — risk med — category: models beside the classifier
  Why: Louhi's decider already retrieves k=7 briefs and votes; adding the neighbours' outcomes as classifier context plus margin-based escalation lets cheap stages decide most intake type/tier calls, saving frontier tokens.
  Done when: on held-out briefs the cascade matches the 9B's accuracy while escalating under a stated fraction, and each escalation is logged with its margin.

- **Pre-mortem pass: before any plan is accepted, a local model lists the three likeliest user corrections, grounded in retrieved past steers** — FEATURE — value 4 — effort S — risk low — category: feed-forward quality
  Why: the user's corrections follow patterns (UI flaws, CPU, missed capabilities). Assumption: nearest-steer retrieval predicts a meaningful share of them.
  Done when: replaying the last 20 recorded user corrections, at least a stated fraction appear among the predicted three for their task.

- **Rerank-and-pack the per-turn context under the 10 KB hook budget by predicted usefulness** — PERFORMANCE — value 4 — effort M — risk med — category: context injection
  Why: injection is capped at 10 KB but filled by lexical and source order. A resident embed/rerank broker keeps hook latency in budget; precompute in the background between turns.
  Done when: bench_hooks stays within its existing latency bar and a replay shows injected notes were referenced more often than with the current packer.

- **Dedupe and cluster the 325-item inbox by embedding, with reranked near-dup review and one-line merged themes** — FEATURE — value 3 — effort S — risk low — category: inbox hygiene
  Why: the inbox is 325 items, many "Later from T-…" fragments; capture's dup check is lexical.
  Done when: running it proposes merges with a shown similarity, and an accepted merge keeps every source id reachable.

- **Failure-signature index: embed every red log and its fix commit so a new red retrieves its past fix before anyone diagnoses** — FEATURE — value 4 — effort M — risk low — category: diagnosis
  Why: "Solved before" hints are lexical; run-cache and fix history already exist locally.
  Done when: a re-introduced past failure surfaces the prior fix commit in the first failure output.

- **wild — User-voice twin: a reviewer that sees only the user's past messages as rubric and objects to each diff before they could**  — FEATURE — value 5 — effort L — risk med — category: feed-forward quality
  Why: wild; the user's words are the best specification of their taste, and nobody has used them as a live reviewer. Needs an off switch and a measured precision, since a crying-wolf twin must be demoted.
  Done when: on a held-out set of past tasks, the twin's objections match later user corrections above a stated precision, and it is silent on tasks the user accepted.

- **wild — Idle-GPU dream lane: overnight, replay the day's closes through current local models and file only the regrets** — FEATURE — value 4 — effort L — risk low — category: unattended
  Why: wild; local models are free and the GPU idles at night, while quality today waits for the user to find misses.
  Done when: the morning card lists replayed closes with disagreements, each disagreement filed with evidence, and a quiet night prints one line.

- **wild — Self-upgrading retrieval: when a ceiling's measure binds, Sampo runs the eval-gated embedder swap (bge-m3 vs qwen3-embedding vs nomic) and ships it through `fm ship`** — FEATURE — value 4 — effort L — risk high — category: self-improvement
  Why: wild; combines the ceiling registry with the installed embedders so improvement needs no prompt. High risk because it ships itself, so it stays behind the existing ship grant and full-suite gate.
  Done when: a staged synthetic binding triggers a branch with the swap, a bench report and a green suite, stopping before merge without a grant.

- **Add a generative yes/no pointwise reranker as the zero-install stage 2** — FEATURE — value 3 — effort S — risk low — category: retrieval
  Why: no reranker exists and none is installed, but qwen3.5 and gpt-oss are, and the pack allows no installs by Sampo itself. Score the top 20 candidates with a yes/no logprob prompt.
  Done when: on the replay bench, reranked top-5 beats dense-only top-5, or the stage is reported as not earning and stays off.

Next question: which of the user's last 30 corrections would a critic panel have caught before they typed them, and which would none of these ideas catch?

Next question: what is the latency and VRAM cost of keeping an embedder, a reranker and a 9B generator resident together on the 16 GB card while Smith runs a job?
