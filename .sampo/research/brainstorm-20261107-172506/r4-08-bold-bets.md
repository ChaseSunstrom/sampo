# Brainstorm — lens: bold bets

- **Put a Sampo Gateway in front of every harness** — FEATURE — value 5 — effort L — risk med — category: platform
  Why: assumption: hooks only exist in Claude Code, and T-0335/T-0336/T-0337 show Codex, Gemini and opencode lack them. A loopback OpenAI/Anthropic-compatible proxy would do retrieval, rerank, context packing, caching and routing at the API layer. Then every model gets the same stack, with no plugin needed.
  Done when: `codex` pointed at the gateway receives a reranked, ≤10 KB lesson block, and the call is logged. With Ollama stopped, the request passes through unchanged.

- **Attempt every routine task twice, once on the shadow local twin** — FEATURE — value 5 — effort M — risk low — category: routing
  Why: local models are free and the GPU idles; T-3750 routes by card claims, not outcomes. A night lane re-runs each closed task on the best local profile at its start commit and checks it against the red-first tests that task shipped. The pass/fail pairs become routing labels measured from real work.
  Done when: `sampo route why <task-kind>` prints a measured local pass rate from at least 20 shadow runs, and routing changes only when the lower bound beats the threshold.

- **Write the oracle blind: tests authored from the ask alone** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: the user keeps finding misses the author's own tests missed (UI gap, CPU regression). A separate local model that never sees the plan or code turns the ask's clauses into executable checks before the work starts.
  Done when: on 10 replayed past asks, the blind checks fail on the diff that was later corrected in at least 6 of them, and false alarms stay under 2 per 10 clean diffs.

- **Grow quiz-verified area digests** — FEATURE — value 4 — effort M — risk low — category: context
  Why: 2,836 research and 2,418 task files can't fit a 10 KB hook, and per-query retrieval returns fragments. A local 27B writes a hierarchical digest per area nightly. It is accepted only if it answers questions auto-generated from the corpus at or above a recall floor, so the digest is checked, not trusted.
  Done when: each area digest is ≤2 KB, `sampo digest check` reports quiz recall, and a stale or low-scoring digest is not injected.

- **Draft best-of-N locally, let the frontier model only review** — FEATURE — value 5 — effort L — risk med — category: token economy
  Why: frontier tokens are the scarce resource and local calls are unlimited. Run N lanes of local Smith on S/M tasks and pick the winner by tests and the blind oracle. The frontier model then reviews one diff instead of authoring it.
  Done when: on 30 S-sized tasks, frontier tokens per closed task fall at least 40% at equal first-pass rate, with a clean fallback to frontier-authored when no draft passes.

- **Predict-and-skip tests, audited by sampling** — PERFORMANCE — value 4 — effort M — risk med — category: CPU
  Why: the CPU goal of 10% at 100 agents is blocked by the test suite's cost (T-3677 says forked calls are 48% of its CPU). A classifier on diff embedding plus run-cache history predicts "cannot fail". Those tests are skipped, and a random 5% are still run to measure the miss rate.
  Done when: the suite's CPU-seconds fall at least 30% on a 50-lane replay, the audited miss rate stays under 0.5%, and one skipped-test failure automatically disables skipping for that module.

- **Tripwire local injection screening on tool results** — SECURITY — value 4 — effort M — risk low — category: injection
  Why: T-0791 lists injection defenses as deferred, and Ward guards commands, not content flowing in. A kNN-plus-small-classifier over fetched pages and tool output flags instruction-shaped text before it reaches the frontier context. It may only tighten (quarantine and label), never loosen.
  Done when: a planted-instruction corpus is flagged at ≥90% with ≤1% false positives on 500 clean tool results, and the hook adds under 30 ms.

- **Scrub outbound prompts for secrets locally** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: the constraint is local-first and nothing is sent without a setting. A local pass over the assembled prompt (secrets, tokens, private paths, a per-project "do not send" list) before any frontier call, with a ledger of what was masked.
  Done when: a seeded-secret test never leaves the box in the captured request, and `sampo egress` lists each masked span by kind.

- **Compile the reference image into a numeric layout spec** — FEATURE — value 4 — effort M — risk med — category: UI quality
  Why: the user had to point out an empty grid slot (T-3755) and cited reference boards. A VLM runs once to extract the grid, panel counts, spacing and palette into a machine spec. Every render is diffed against it by number before any critic speaks.
  Done when: the spec for the Board reference reproduces its 9-panel grid, and a render with an empty slot fails the check with the cell named.

- **Train a trajectory value head to prune lanes early** — PERFORMANCE — value 4 — effort L — risk med — category: fleet
  Why: at about 100 agents, CPU goes to runs that end rejected. A small head over embedded steps (labelled by whether the task closed and held) scores a run mid-flight. Low-value lanes are paused or escalated, which cuts waste.
  Done when: on held-out lanes, pruning at step N removes ≥25% of CPU spent in eventually-rejected runs while cutting fewer than 5% of eventual successes.

- **Wild: self-play from the repo's own history** — FEATURE — value 4 — effort L — risk low — category: exam
  Why: wild. Mask a closed task's diff, roll back to the start commit, and have the local stack redo it against that task's real tests, nightly and free. It becomes an always-on exam and a stream of traces for T-2995, with no frontier cost.
  Done when: `sampo selfplay report` shows a pass rate per model and area for the last 7 nights.

- **Wild: store frontier answers as a reusable annuity** — FEATURE — value 4 — effort M — risk low — category: distillation
  Why: wild. Every novel task the frontier model solves, once verified green, is embedded and stored with its plan and diff. Later local runs retrieve the nearest solved exemplars as few-shot, so each expensive solve pays out repeatedly.
  Done when: for repeat-shaped tasks, local first-pass rate rises at least 15 points with exemplars versus without, measured on the same set.

- **Wild: nightly per-project LoRA on the user's accepted work** — FEATURE — value 3 — effort L — risk high — category: local models
  Why: wild. 16 GB fits a QLoRA on a 4B model. Train on accepted diffs and plans only, gated against the base model on a held-out slice, with adoption blocked unless it wins. Assumption: tooling for training exists in ~/.cache without new installs.
  Done when: an adapter ships only if it beats base on held-out project tasks, and `sampo models` shows its digest and a one-command rollback.

Next question: What would a week of measured shadow runs show about which of Sampo's current model calls the zero-model arm already beats?
Next question: Which single Gateway-level behaviour (cache, scrub, route) would the user notice first, and on which harness?
