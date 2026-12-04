# Brainstorm — lens: deepen: context

- **Run a context ledger per turn, keyed by source** — FEATURE — value 5 — effort M — risk low — category: context
  Why: cache reads are ~70% of tokens (12B/week), median first-reply context is 278k; nobody can cut what isn't attributed. Combines "tree-shake rules", "diff-inject digest" and "burn bytes out of the main thread" under one measurement. Assumption: hooks can tag the bytes they inject.
  Done when: `sampo context ledger` prints a session's resident tokens split by source (rules, digest, skills, hook injections, tool output, user) summing to within 2% of the transcript's measured input tokens.

- **Gate every context cut on a guard-survival fixture** — FIX — value 5 — effort M — risk low — category: context/guard
  Why: the request pairs "lean" with "guard intact". Fold "verify guard survives compaction", "order truncation by weight" and "starve to 5%" into one test: after any cut (compaction, truncation, minimal profile), the Ward's refusals and the user's direction still fire.
  Done when: a fixture suite replays a fixed list of dangerous commands and the "direction" prompt through a cut context at 100/50/20/5% budgets; CI fails if any Ward refusal or direction clause is lost.

- **Pin a never-truncate core with a checksum sentinel** — SECURITY — value 5 — effort S — risk low — category: context/guard
  Why: the digest "cuts off after eight items" and the direction memory was buried (T-3839). Assumption: truncation can silently drop the guard.
  Done when: the injected core carries a hash line; a hook compares it per turn and `sampo doctor` flags, with test, any session where the core is absent or altered.

- **Set a hook latency budget and enforce it in bench** — PERFORMANCE — value 4 — effort S — risk low — category: context/hooks
  Why: the open question "what is the hook p95 budget" is unanswered, yet `bench_hooks.py --runs 20` is a gate. Assumption: no number is currently asserted.
  Done when: bench_hooks fails if any hook's p95 exceeds a stated ms budget stored in one file, and the budget is printed in the output.

- **Replace re-injection with context deltas** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: combine "stub unchanged re-reads" and "diff-inject digest": a content-hash store means a repeat file read or digest becomes a 20-token pointer plus a changed-lines diff.
  Done when: on a recorded session, the second identical read injects ≤5% of the first's tokens, and the model's answers on a replay eval are unchanged.

- **Give each child role a context manifest with a budget** — FEATURE — value 4 — effort M — risk low — category: context/agents
  Why: Kalevala session steps and brainstorm children run headless and need no full profile; the commits show session steps already get restricted tools. A manifest lists the rules, digest and hooks allowed per role and a token cap.
  Done when: a Kalevala session's first-turn context is ≤ a stated cap (e.g. 15k) and `sampo context ledger` shows no resident item outside its manifest.

- **Add a cost-knee restart with a handoff** — FEATURE — value 4 — effort M — risk med — category: context
  Why: per-turn cost grows with context; at a measured knee, a fresh session with a task brief is cheaper than the next 50 turns. Assumption: a checkpoint can carry the state.
  Done when: past a threshold, Sampo writes a ≤2k-token handoff, and a replay shows the restarted session finishing the same task in fewer total tokens with the same tests passing.

- **Cite-or-cut: drop injections never used** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: skill and lesson injections are only worth tokens if the model uses them; the user wants skill use measured. Log each injection and whether a later action referenced it; demote the dead ones.
  Done when: a weekly report lists injections with a use rate under X%, and removing one is gated by a replay that shows no regression.

- **Wild: Zero-resident mode with a 200-token index and a `recall` verb** — FEATURE — value 4 — effort L — risk high — category: context — wild
  Why: if context is the cost, the extreme is nothing resident but pointers; the cache-read bill then falls steeply. Assumption: models recall reliably when offered.
  Done when: a flagged session runs a benchmark task at ≤10% of the baseline's resident tokens with an equal pass rate and no Ward bypass.

- **Wild: Context budget as a game — rank which rules break first under starvation** — FEATURE — value 3 — effort M — risk low — category: context — wild
  Why: starving a session at 5% and recording which rules go unobeyed gives an empirical priority list that decides which rules go in the pinned core and which can be recalled on demand.
  Done when: a generated table orders every resident rule by failure rate at each budget, and the pinned core is built from it.

- **Wild: A "context diet" nightly Kalevala tower** — FEATURE — value 4 — effort M — risk med — category: context/self-improve
  Why: the user's steer is that the engine improves itself; a tower job proposes one cut a night (a rule shortened, a hook trimmed), proves it with the guard fixtures and the replay, and files it only if all pass.
  Done when: over a week, the tower files cuts that each reduce the ledger without a single fixture failing, and records rejected ones so they aren't retried.

- **Count budgets in real tokens, not bytes** — FIX — value 3 — effort S — risk low — category: context
  Why: size-gated hooks use bytes, which misjudge code versus prose. Assumption: byte caps are used now.
  Done when: every size gate reads one tokenizer-based function, and a test shows the same text measured in tokens on both paths.

- **Anchor compaction to the user's verbatim steers** — FIX — value 4 — effort M — risk low — category: context/guard
  Why: the standing rules and the direction document must survive summarization intact; the user's repeated steers show drift is costly.
  Done when: after a forced compaction, a check finds each standing-rule line verbatim in the new context, and a mismatch triggers re-injection.

Next question: What fraction of the 278k median first-reply context is Sampo-injected versus Claude Code's own, and does the answer change the ranking above?
Next question: Which guard fixtures can run with zero model calls, so the lean-and-safe gate costs nothing per commit?
