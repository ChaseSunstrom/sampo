# Brainstorm — lens: unspoken needs

- **Ask-class ledger from re-asks** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: the user's pattern is "I shouldn't need to say that" (UI gap, CPU, embeddings), but the pack has no store of *what class* each correction fell into. assumption: steers and captured tasks T-3748…T-3765 can be classified by embedding into 5–10 recurring classes (layout, perf-regression, unused-capability, rename residue).
  Done when: `sampo misses` lists each class with its count, last occurrence, and whether a pre-ship check exists for it; a class with no check is flagged.

- **Capability-gap interrogator: "why don't you use X?"** — FEATURE — value 5 — effort M — risk low — category: self-audit
  Why: the user asked "how come you never did that either?" because embeddings were never considered. Nothing prompts Sampo to compare itself to the obvious technique per component.
  Done when: a nightly local-model job takes each module's purpose, lists the 3 standard techniques in its field, and files an inbox item for any technique with no ponytail note or measure; the embeddings/reranker case is rediscovered from a clean start in a replay test.

- **Ceiling registry with binding probes** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: every module carries a ponytail note ("embeddings if synonyms matter") and none is ever measured. assumption: notes are greppable by a stable phrase.
  Done when: `sampo ceilings` lists every note with a probe (e.g. paraphrase recall@5 of recall.py on closed briefs); a probe crossing its threshold files a gated upgrade task.

- **Synonym-miss replay bench for lookups** — PERFORMANCE — value 4 — effort S — risk low — category: retrieval
  Why: no one knows whether lexical BM25 loses to bge-m3 on this corpus. Louhi already has vectors for closed briefs.
  Done when: a command replays the titles of closed briefs as paraphrased queries against recall/which/callcards, prints lexical vs hybrid recall@1/@10, and the result is stored in the ceiling registry.

- **Premise check at capture** — FIX — value 4 — effort S — risk low — category: intake
  Why: dropped items ("Baseline red… green on HEAD", "premise refuted by review", "measured, not built") show tasks filed on false premises and cost cycles.
  Done when: capturing a FIX that names a failing command runs it once (or cites the last run-cache result) and annotates the item "reproduces / does not reproduce" before it enters the queue.

- **Steer-to-pre-close-check compiler, with a trap test** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: the user's steers are stored as text and enforced by sweeps; the UI gap and CPU regression each became a gate only after a complaint. assumption: most steers reduce to a lint, a measurement or a critic prompt.
  Done when: storing a steer emits either an executable check or an explicit "not checkable: why", and each check ships with a trap fixture that makes it fail.

- **Multi-clause ask ledger** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: the latest message has four asks ("embeddings", "reranker", "in addition to the classifier", "AI and pipelining", "quality without failure"). Each is a separate deliverable but is filed as one item (T-3765).
  Done when: an incoming message is split into numbered clauses, each tracked to a task or an explicit decline, and close refuses while any clause is open.

- **Idle-GPU "ask-ahead" lane** — FEATURE — value 3 — effort M — risk med — category: devices/agents
  Why: local models are free and the 5070 Ti sits idle between sessions; the cost is only the CPU goal. assumption: the GPU lease/back-off is built.
  Done when: while the box is idle, a local model drafts answers to the top predicted follow-ups per active task, saved under 10 KB, and the next session reports a hit rate.

- **Claim expiry and re-measure** — FIX — value 4 — effort M — risk low — category: regressions
  Why: "I thought performance was fixed 600 tasks ago." A fix is recorded closed and never re-checked.
  Done when: closing a PERFORMANCE or UI fix records its metric and threshold, and a scheduled job re-runs it, filing a regression item when it crosses.

- **Docs/README claim verifier** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: the README states strong claims (stops commands, proves work); the user finds the gaps by asking. assumption: claims are extractable into runnable checks.
  Done when: each README sentence with a number or capability maps to a command that passes in CI, or is flagged unverified.

- **Wild: Taste calibration session** — FEATURE — wild — value 4 — effort M — risk low — category: delight
  Why: assumption: ten minutes of A/B screenshot and plan choices by the user would yield a per-user taste fingerprint, so the critic stage can learn rubrics before any complaint.
  Done when: the session writes a rubric file, and a held-out set of past UI misses is predicted above the zero-model baseline.

- **Wild: Time-capsule twin** — FEATURE — wild — value 3 — effort L — risk low — category: regressions
  Why: assumption: replaying the same exam against Sampo from 600 tasks ago and HEAD would reveal what quietly regressed (CPU, hook latency) without anyone noticing.
  Done when: a command checks out a past tag in a scratch directory, runs the bench, and prints per-metric deltas.

- **Wild: Anniversary audit** — FEATURE — wild — value 3 — effort S — risk low — category: trust
  Why: assumption: re-asking each closed FIX "does this still hold?" at 100, 300 and 600 tasks later would catch silent drift.
  Done when: closed FIX items older than N tasks are re-verified automatically, and a stale one reopens with the measured delta.

Next question: Which of the user's past surprises ("I shouldn't need to say this") share a detectable signature in the text of the diff or screenshot, so a critic could flag them without knowing the steer?

Next question: Does the user read the close receipt at all, and if not, where should pre-ship catches be shown so they are noticed?
