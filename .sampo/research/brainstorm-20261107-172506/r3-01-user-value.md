# Brainstorm — lens: user value

- **Replay the user's last 30 days of corrections as a "would Sampo have caught it" exam** — FEATURE — value 5 — effort M — risk low — category: feed-forward quality
  Why: the user's complaint is that Sampo improves only after they name a miss (UI gap, CPU, embeddings). The pack holds those messages plus steers, but nothing measures first-time-right.
  Done when: `sampo exam firsttime` replays ≥20 past user corrections against the pre-fix state and prints the catch rate per class, with a zero-model baseline beside it.

- **Compile each stored steer into a runnable pre-close check in the same turn** — FEATURE — value 5 — effort M — risk med — category: rubric gates
  Why: steers like "UI work catches its own layout flaws" exist as prose; the standing rule already says every steer needs an automatic check, but the pack shows T-3755 and T-3757 arriving only after the user complained.
  Done when: storing a steer via `fm decide --check` yields a check that fails on a planted violation fixture, and `fm doctor` names any steer without one.

- **Ceiling register: turn every "if X starts to matter" comment into a live probe** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the pack says ponytail notes in recall, which, callcards and others name embeddings as the upgrade, yet none was ever measured, so none fired.
  Done when: a scan lists every ceiling comment with a registered measure, and a synthetic paraphrase corpus makes at least one report "binds" or "does not bind" with a number.

- **Replay-bench lexical vs embedding vs hybrid+rerank on real past queries** — PERFORMANCE — value 4 — effort M — risk low — category: retrieval
  Why: no reranker exists and embeddings are used in only three places; the main thread asked directly whether they would help "massively". Closed briefs and lessons supply ground-truth pairs.
  Done when: one table gives recall@1/@10 per corpus (lessons, briefs, which, cards) for BM25, bge-m3, and hybrid+rerank, and a lookup switches only where the gain exceeds a stated margin.

- **Pre-mortem the user's likely correction before any plan or UI is shown** — FEATURE — value 4 — effort M — risk med — category: prediction
  Why: user words show repeated "I shouldn't need to say this"; the corrections are retrievable by embedding against nearest past steers.
  Done when: a plan or UI close carries at most 3 predicted corrections with the retrieved steer cited, and a held-out replay shows precision above a set floor, with low-precision critics demoted automatically.

- **Screenshot-vs-reference critic gate for UI work** — FEATURE — value 4 — effort L — risk med — category: visual QA
  Why: the empty-grid-slot beside TESTS was found by the user (2026-11-07); the local vision model and the reference board image exist.
  Done when: a planted empty-slot render fails the gate before display, a clean render passes, and the gate degrades to a deterministic layout lint without Ollama.

- **Cascade runner with margin gate, used as the only shape of a model call** — FEATURE — value 4 — effort M — risk low — category: routing
  Why: the pack lists purposes routing (T-3744) but no escalation rule; local compute is free and frontier tokens are scarce.
  Done when: a job runs a small model, kNN, then a larger model, escalating only below a margin, logs each escalation, and one contract suite passes both with and without Ollama.

- **Dedupe and cluster the 325-item inbox at capture** — FEATURE — value 3 — effort S — risk low — category: intake
  Why: the inbox count is in the pack, and the capture duplicate check is lexical.
  Done when: capturing a paraphrase of an open item proposes a merge, and a one-off pass on the current inbox reports clusters for the user to accept in bulk.

- **Rerank-pack the per-turn context under the 10 KB hook budget** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: injected notes are budgeted per source; ranking by predicted usefulness should beat fixed slices, and the hook latency budget must still hold.
  Done when: the bench_hooks run stays within its bar and a replay shows the injected set matches the lessons the session actually used more often than the current packing.

- **Failure-signature index: a red test retrieves its past fix** — FEATURE — value 3 — effort M — risk low — category: diagnosis
  Why: run-cache and closed task history already exist; flaky triage and diagnosis are on the user's list.
  Done when: a repeated red from history surfaces the earlier fix commit in the first diagnosis line in a replay of ≥10 past failures.

- **Wild: User-voice twin that reviews each diff using only the user's past messages as its rubric** — FEATURE — value 4 — effort L — risk med — category: feed-forward quality
  Why: assumption: the user's taste is recoverable from their message history; wild.
  Done when: on a held-out set of past tasks the twin predicts the user's actual objection with measured precision, and it has an off switch.

- **Wild: Idle-GPU "dream lane" replays the day's closes and files only the regrets** — FEATURE — value 3 — effort M — risk low — category: overnight
  Why: local models are free and the GPU idles at night; wild.
  Done when: next morning's card lists regrets with evidence, or says none, and the run is stopped when the box is busy.

- **Wild: Self-upgrading ceilings: when a probe binds, Sampo runs the eval-gated swap and ships it via `fm ship`** — FEATURE — value 4 — effort L — risk high — category: meta-miss
  Why: the user shouldn't have to ask "how come you never did that"; the ship gate and grant rules already exist; wild.
  Done when: a synthetic bound ceiling triggers a task that benches candidates, swaps only if the margin holds, and records the decision without prompting the user.

Next question: Which three of the user's past corrections would have been caught by a rule that is mechanical (no model), and how much of the "first time right" gap closes with those alone?
Next question: What does the user actually read at close, and is the predicted-correction line something they would trust enough to act on rather than skim?
