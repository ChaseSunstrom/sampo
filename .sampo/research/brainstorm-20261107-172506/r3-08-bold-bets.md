# Brainstorm — lens: bold bets

- **Reconstruct the ask from the diff alone** — FEATURE — value 5 — effort M — risk low — category: feed-forward quality
  Why: the user keeps having to name misses. Nothing checks whether the work was understood before they see it. A local model that sees only the diff and test output, never the plan, writes "what was asked". Embedding distance to the real ask flags misreads for free.
  Done when: on 20 replayed closed tasks with seeded misreadings, the round-trip check flags at least 80% of the seeded ones and under 10% of the correct ones.

- **Replant historical bugs to test the gates** — FEATURE — value 5 — effort L — risk med — category: verification
  Why: the gates (UI QA, CPU, Ward, critics) are only proven by misses the user finds. Take real fix commits, re-introduce each bug class in a scratch worktree, and check that some gate fires. A silent gate is itself a finding.
  Done when: `sampo gates mutate` reports catch rate per gate over at least 30 replanted bugs and files a task for each uncaught class.

- **Warn on edits that resemble a later-fixed diff** — FEATURE — value 4 — effort M — risk low — category: retrieval
  Why: the repo records commits that were fixed by a follow-up. Embed pre-fix diffs, then at edit or close time retrieve the nearest ones and show the fix that followed. Failure-signature indexing starts from a red log. This starts from a diff nothing has flagged yet.
  Done when: replaying 15 known fix-after-fix pairs, the later fix appears in the top 3 for at least 10, and the hint costs under 50 ms in the hook.

- **Give the frontier model a `recall` tool instead of pushing notes** — FEATURE — value 4 — effort M — risk low — category: context
  Why: push injection is capped at 10 KB and ranked blind. An MCP tool backed by hybrid retrieval plus rerank lets the agent pull what it needs. Without Ollama it degrades to BM25 behind the same tool.
  Done when: the tool works in the Claude Code plugin with and without Ollama, and per-turn pushed bytes fall on a replay bench with no drop in first-time-pass rate.

- **Measure injected context by randomly withholding it** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: assumption: nobody knows which injected lessons change outcomes. Withhold a note on about 5% of turns, then compare outcomes (retries, corrections) by note. Learn-to-rank on usage labels exists as an idea. This is the causal version, and it prunes dead notes.
  Done when: `sampo recall value` ranks notes by measured lift with a confidence interval, and notes with no lift are dropped from default injection.

- **Fuzz UI states before any screenshot critic** — FEATURE — value 4 — effort M — risk low — category: UI QA
  Why: the empty grid slot beside TESTS was an empty-data layout flaw. Render each panel across a matrix (empty, one item, 500 items, long strings, narrow and wide docks, reduced motion), then run geometry lint on every cell.
  Done when: the matrix runs headless in under 60 s, and the old TESTS-slot flaw is reproduced as a failing cell on the pre-fix commit.

- **Mint calling cards from successful traces** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: Smith traces are saved as training data (T-2995), and calling cards are hand-made generators (T-3160). Mine repeated command sequences from green runs, parameterise them, verify them against the originals, and propose cards.
  Done when: from 100 stored traces at least 3 new cards are minted, each reproducing its source runs' outputs.

- **Tune Sampo's magic numbers nightly against replay** — PERFORMANCE — value 4 — effort L — risk med — category: self-tuning
  Why: k=7, 4 votes, the 110-char digest cut and the 10 KB budget were each set once by hand. Register each with an objective and a replay bench, search overnight on local compute, and ship winners through `fm ship`.
  Done when: at least 5 constants are registered, one nightly run changes at least one with a measured gain, and a no-gain run changes nothing.

- **Run routine task classes fully local, with frontier audit by sample** — FEATURE — value 5 — effort L — risk high — category: cost
  Why: local models are free and frontier tokens are scarce. Where Smith plus calling cards already passes the exam for a task class, run it locally and have the frontier audit only a sampled fraction and any low-margin case.
  Done when: one task class (for example docs or inbox dedupe) runs with zero frontier tokens, audited at 20%, with a pass rate within 3 points of the frontier arm.

- **Trace every diff line to an ask clause** — FEATURE — value 3 — effort M — risk low — category: scope
  Why: multi-part asks lose clauses, and unrequested changes slip in. Embed each ask clause and each hunk, then show uncovered clauses and orphan hunks at close.
  Done when: on 10 replayed asks with a dropped clause or an extra hunk, the matrix flags the right item in at least 8.

- **wild — Speculate the agent's next reads while the frontier model thinks** — FEATURE — value 3 — effort L — risk high — category: latency
  Why: assumption: much of a turn's tool use is predictable reads and greps. A cheap local model guesses the next 2–3 and warms their results. Results are used only if the real call matches, which keeps correctness and bounds CPU.
  Done when: on replayed sessions at least 25% of reads hit a warmed result, with added CPU under the 10% goal.

- **wild — Have a local model play the user to make intake training data** — FEATURE — value 3 — effort M — risk med — category: cold start
  Why: the intake classifier needs labelled asks, and small projects have few. A model conditioned on the user's real messages writes plausible next asks, and a held-out set of real ones measures whether they help.
  Done when: a classifier trained with the synthetic asks beats one trained without them on real held-out asks for a project with fewer than 20 briefs.

- **wild — Draw memory as a star map where ceilings dim until they bind** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: the Board already has constellation kinds. Project lessons, steers and briefs by embedding, and show each ponytail ceiling as a faint star whose brightness follows its live measure. Seeing a ceiling brighten is how the user finds out about it before asking.
  Done when: the panel renders from real data and a synthetic 10x corpus visibly brightens one ceiling star.

- **wild — Fuzz intake with ambiguity-injected asks** — SECURITY — value 3 — effort M — risk low — category: robustness
  Why: assumption: intake misreads fail quietly. Mutate real asks (drop a clause, add a pronoun, swap a number) and check the classifier abstains or flags the change.
  Done when: abstain-or-flag recall on mutated asks is reported per mutation type, and the worst type gets a fix task.

Next question: Which of these checks can run in the hook path under the latency budget, and which need a background lane with results surfaced next turn?
Next question: What is the smallest set of historical user corrections that would make a first-time-right replay suite credible?
