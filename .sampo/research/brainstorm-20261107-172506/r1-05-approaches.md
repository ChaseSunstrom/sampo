# Brainstorm — lens: approaches

- **Build one shared semantic substrate, then migrate callers** — FEATURE — value 5 — effort M — risk med — category: retrieval
  Why: recall, which, callcards, lib cards, find --rank and capture dedupe each carry their own lexical ponytail note, and embeddings live in three isolated places. A single `semantic` module would hold a content-hash-keyed vector cache, hybrid BM25 plus vector fusion (RRF), and lexical-only fallback when Ollama is absent. The trade-off is one more shared dependency, against N bespoke upgrades that each wait for a complaint.
  Done when: with Ollama stopped, `sampo recall` returns the same results as today; with it running, a synonym-only query ("remove" vs "delete") finds the target in the top 5, on a fixed fixture.

- **Embed at write time, not query time** — PERFORMANCE — value 4 — effort S — risk low — category: hook latency
  Why: hooks run under a latency budget and a 10 KB note cap. Capture, close and decide already hold the text, so each can compute and append its vector then. A hook does only a dot-product scan over a precomputed matrix. Trade-off: a stale or missing vector falls back to BM25 for that item. Assumption: vector counts stay in the thousands, so a pure-Python scan is fast enough.
  Done when: the hook bench shows the semantic path adds under 10 ms p95 at 5k vectors, with zero model calls on the hook path.

- **Synthetic paraphrase eval that turns every ceiling into a number** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: nothing measures whether the ponytail ceilings bind. A local 9B paraphrases each past lookup's target ("how did we handle X" written 3 ways, no shared stems), and the harness reports lexical recall@5 against hybrid recall@5. This is the measure that was never attached to the ceilings. A ceiling "binds" when the gap exceeds a threshold, and the upgrade then ships on the number, not on a user complaint. Trade-off: synthetic queries can be unrepresentative, so replay real logged queries alongside them.
  Done when: `sampo ceilings` lists every "if X starts to matter" note with its measured gap, and at least one shows a number.

- **Ceiling registry scanned from source comments** — CLEAN — value 4 — effort S — risk low — category: meta-miss
  Why: the user's complaints come from upgrades that were named but never scheduled. A scanner collects "ponytail", "if X starts to matter" and TODO-upgrade markers into a registry with owner, measure and status, and fails `sampo doctor` when a marker has no measure. This is the lightweight, do-less version of the previous idea.
  Done when: adding a marker comment without a measure turns `sampo doctor` red naming the file and line.

- **Rerank with a generative yes/no scorer before reaching for a cross-encoder** — FEATURE — value 4 — effort M — risk med — category: reranking
  Why: no reranker exists and none is installed. Qwen3-style rerankers are just an LLM scoring "relevant? yes/no" on query and passage. The local qwen3.5-4b can do this over the top 20 candidates with no new install. Trade-off: slower than a real cross-encoder, and it may miscalibrate. Gate it by running only when the top-1 and top-2 hybrid scores are close.
  Done when: on the paraphrase eval, rerank lifts recall@1 by a stated margin over hybrid alone, at under 2 s for 20 candidates.

- **Retrieval-augmented classification with a margin-based cascade** — FEATURE — value 5 — effort M — risk med — category: classifier
  Why: Louhi's decider already has a kNN baseline that needs 4 votes of 7 neighbours. Put the neighbours' labels and briefs in a small model's prompt as few-shot examples. Escalate in order: kNN unanimous → 4B with neighbours → frontier only on a low margin. This covers intake type, tier and reviewer lens, and cuts frontier tokens on the easy majority. Trade-off: more moving parts, so log which rung answered.
  Done when: on held-out intake decisions, the cascade matches the frontier's label at or above an agreed rate while at least half the decisions resolve below the frontier rung.

- **Retrieve past steers as a pre-close rubric** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: the user said "I shouldn't even need to say stuff like that", and the 40-plus standing steers are only enforced when someone remembers them. Embed each steer, retrieve the five closest to the diff and task, and have a local critic answer each as pass or fail before the result is shown. The trigger is the work itself, not a failure. Trade-off: false alarms, so report only fails that quote the relevant diff lines.
  Done when: replaying the 2026-11-07 empty-grid-slot diff against the steer corpus flags the UI-layout steer before the close.

- **Deterministic geometry check first, vision critic second** — FEATURE — value 4 — effort M — risk low — category: UI QA
  Why: an empty grid slot is detectable from DOM boxes (gaps, overflow, orphan cells) with no model at all. Only what geometry can't judge (taste, resemblance to a reference) goes to a local vision model comparing the screenshot against the reference image. This is the do-less ordering, cheapest signal first. Assumption: gemma4 or another installed model has vision.
  Done when: a fixture page with one empty grid cell fails the geometry check; a clean page passes, with the vision stage skipped.

- **Shadow-run vector against lexical on real traffic before switching** — PERFORMANCE — value 3 — effort S — risk low — category: measurement
  Why: this is the cautious approach that avoids a blanket swap. For a week, log each lookup's lexical and hybrid top-5 and the item the session later cited or opened. Switch a module only where hybrid wins. Trade-off: delays the benefit, but yields per-module evidence and rules out regressions.
  Done when: a per-module table of win, tie and loss counts exists and drives which modules default to hybrid.

- **Self-consistency vote for cheap local stages** — FEATURE — value 3 — effort S — risk low — category: confidence
  Why: local models are free, so run a decision 3 times at varied temperature. Agreement means accept; disagreement is a free abstain signal that escalates to a bigger model. This calibrates confidence without training. Trade-off: GPU time, which is unlimited per the constraints, but not the latency of a hook.
  Done when: on the intake set, disagreement predicts the cases the 4B gets wrong with AUC above a stated floor.

- **Dedupe and cluster the 325-item inbox by embedding** — FEATURE — value 3 — effort S — risk low — category: intake
  Why: the inbox is large and the dedupe check is lexical. Agglomerative clustering with a similarity threshold proposes merges, and a local model writes the one-line union. Trade-off: over-merging, so merges are only proposed, never applied silently.
  Done when: the inbox collapses to a smaller number of proposed clusters, and spot-checked clusters are mostly true duplicates.

- **Wild: surprise detector in embedding space** — FEATURE — value 3 — effort M — risk med — category: feed-forward quality
  Why: wild. Embed each finished diff and summary and compare to the project's closed-task distribution. A far outlier means "unlike anything we've shipped", so spend extra review before showing it. It needs no labels and no failure first. Assumption: distance correlates with later user corrections, which is testable on history.
  Done when: outliers by this score show a higher later-fix rate than the median on closed tasks.

- **Wild: speculative pre-fetch while the user is idle** — PERFORMANCE — value 3 — effort M — risk med — category: pipelining
  Why: wild. Local models are free and the GPU idles between turns. Predict the next prompt's likely topic, then pre-run retrieve, rerank and classify and cache the result so the hook only reads a file. This moves all model latency off the hook path. Trade-off: wasted compute, and a wrong guess just falls through to the normal path.
  Done when: cache hit rate on a replayed session is measured, and hits cost no model call in the hook.

- **Wild: pipeline as a declared DAG with a free-arm baseline per stage** — FEATURE — value 4 — effort L — risk high — category: pipelining
  Why: wild. Retrieve, rerank, classify, generate and verify become declared stages, each with a lexical or rules arm, a local arm and a frontier arm. A router picks the cheapest arm that beats its baseline on that stage's exam, which reuses the existing rule "a free arm that beats the session arm is a top gap". Trade-off: framework weight, so build it only after two stages are proven by hand.
  Done when: one real pipeline (intake) runs from a stage declaration and `sampo exam` prints each stage's arm scores.

- **Wild: let the local model write the quiet-miss report nightly** — FEATURE — value 3 — effort M — risk med — category: feed-forward quality
  Why: wild. Each night a local model takes the day's diffs and the steer corpus, writes the corrections the user would likely have made, and files them as inbox items. The user sees the misses before encountering them. Trade-off: noise, so cap it at three items and require quoted evidence.
  Done when: a night's report has at most three items, each with a quoted diff line and a named steer.

Next question: which lookups' real queries are logged today, so the paraphrase eval and shadow-run have ground truth to start from?
Next question: what is the lowest-cost rung that already answers most intake decisions, and does it need a model at all?
