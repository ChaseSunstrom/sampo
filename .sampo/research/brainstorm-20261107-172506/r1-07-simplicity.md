# Brainstorm — lens: simplicity

- **Replace every lexical lookup with one `sampo find` backed by a single embed+rerank index** — CLEAN — value 5 — effort M — risk med — category: retrieval
  Why: recall.py, which.py, callcards.rank, lib cards, find --rank, capture dedupe and "Solved before" each carry their own BM25/idf code and ponytail note; seven rankers, none measured. One shared index (bge-m3 vectors, lexical fallback when Ollama is absent) deletes six of them.
  Done when: the six per-module rankers are removed, all their existing tests pass against the shared index, and with Ollama stopped `sampo find` still returns lexical results.

- **Make each ponytail ceiling a one-line registered measure** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the pack says no ceiling has ever fired because nothing measures them. Replace the comment with a structured `# ceiling: <metric> <threshold> <upgrade>` that a single `sampo doctor` row evaluates.
  Done when: grepping for "if synonyms start to matter" finds none, and `sampo doctor` lists every ceiling with its current value and threshold.

- **Add a confidence-gated cascade as the only model-call shape** — CLEAN — value 4 — effort M — risk low — category: pipeline
  Why: classifier, retrieval-vote, and second-read each call models differently. One `cascade(task, stages)` helper (rules → kNN → small model → frontier) with abstain-to-next-stage gives every decision the same escalation path and a single place to log which stage answered.
  Done when: intake type/tier and test selection both use `cascade`, and the log shows the stage that answered for each call.

- **Ship a single "pre-flight" check list drawn from stored steers** — FEATURE — value 5 — effort M — risk low — category: feed-forward
  Why: the user said "I shouldn't even need to say stuff like that" about a layout flaw; steers are already stored as rules. At task close, retrieve the 5 nearest steers to the diff, and ask a local model one yes/no question per steer. No new rubric language.
  Done when: replaying the empty-grid-slot case against the pre-flight flags it before the user sees it.

- **Delete the second model profile table: purposes live in the model's own card** — CLEAN — value 3 — effort S — risk low — category: models
  Why: T-3744 added `purposes` tags beside profiles; two sources of truth drift. Read purposes from the one profile file and drop the routing table.
  Done when: `for_purpose` has no hard-coded list and a new profile is routable by editing one file.

- **Cap the injected context at a ranked top-N instead of a per-source budget** — PERFORMANCE — value 4 — effort M — risk med — category: hooks
  Why: the hook budget is 10 KB split across sources. Pool every candidate (lesson, decision, brief), rerank, and fill the budget from the top. One rule instead of per-source quotas.
  Done when: the hook stays under 10 KB and under its latency budget, and a bench shows equal or better recall of the needed lesson.

- **Run one "does Sampo help?" number on every ship, nothing else** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: many ideas ask for dashboards. Keep a single figure (held-out tasks passed vs plain) in `sampo doctor`.
  Done when: `sampo doctor` prints the number with its date, and a stale number shows as red.

- **Make the zero-model path the tested default** — CLEAN — value 4 — effort S — risk low — category: reliability
  Why: the constraint is clean degradation without Ollama or a GPU. Run the suite once a day with no model reachable and fail on any difference in verdict shape.
  Done when: the CI job with Ollama blocked passes, and each model-using feature has a lexical fallback test.

- **Collapse the intake classifier's labels to the ones that change an action** — CLEAN — value 3 — effort S — risk low — category: classifier
  Why: type, tier and others are predicted, but only some alter routing. Drop outputs nobody consumes. Assumption: some labels are unconsumed.
  Done when: every predicted label has a named consumer in code, or is removed.

- **wild — Let the inbox dedupe itself overnight to one line per theme** — FEATURE — value 4 — effort M — risk med — category: inbox
  Why: the 325-item inbox, with embeddings already used for moonshot dedupe. Cluster, show one representative per cluster, keep the rest folded.
  Done when: the inbox view shows fewer than 60 rows for the current 325, and unfolding any cluster shows its members.

- **wild — Predict the user's correction with a nearest-steer diff critic** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: the user's recurring pattern is naming a miss after the fact. Embed each past correction with the output it followed; before showing new output, retrieve the nearest correction and ask a local model whether it applies.
  Done when: on a held-out set of past corrections, the critic flags at least half of them before the user does.

- **wild — Delete the model registry; ask Ollama what is installed at call time** — CLEAN — value 3 — effort S — risk med — category: models
  Why: profiles drift from disk (a model that won't load, one removed). Query the server, intersect with a short purpose-hint file, and drop the rest.
  Done when: removing a model from Ollama makes it disappear from routing without any Sampo edit.

- **wild — One reranker, used as a universal "is this relevant?" judge** — FEATURE — value 4 — effort M — risk low — category: pipeline
  Why: no reranker exists. A single local cross-encoder scoring (query, item) serves lessons, which-verb, duplicate checks, and test selection, replacing separate thresholds with one calibrated one.
  Done when: all four callers use the one scorer, and its threshold is set from a single bench.

Next question: Which of the seven lexical rankers actually returns a wrong top result on real queries today, so the first migration targets a measured miss?
Next question: What is the smallest set of steers that would have caught the layout flaw and the CPU regression before the user did?
