# Brainstorm — lens: deepen: meta-miss

- **Ceiling Ledger with Binding Probes** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: recall.py, which.py, callcards.rank, lib cards, find --rank and capture dedupe each carry a ponytail note naming embeddings as the upgrade, and nothing measures whether any binds. The user found this by asking, not by a signal.
  Done when: `sampo ceilings` lists every ponytail/"if X starts to matter" comment with file:line, a registered probe and its latest value, and `fm doctor` fails on any ceiling with no probe.

- **Paraphrase-Miss Probe per Lookup** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the probe for lexical ceilings is "does a synonym query miss". Closed briefs, lessons and verbs give free ground truth (title to body), as Louhi's embedder bench already does for briefs.
  Done when: each lexical lookup reports recall@1/@10 of BM25 against bge-m3 on a locally generated paraphrase set, and the ceiling reads "bound" when the gap exceeds a stored threshold.

- **Ceiling Auto-Upgrade Task Filing** — FEATURE — value 4 — effort S — risk low — category: meta-miss
  Why: the user's complaint is that upgrades wait for them to name a miss. A bound probe should file a gated task with the measure, the evidence and the named upgrade already attached.
  Done when: a synthetically bound probe produces exactly one open task, not duplicated on re-run, whose body quotes the ceiling comment and the probe values.

- **Ceiling Shadow Mode** — FEATURE — value 5 — effort M — risk med — category: meta-miss
  Why: eval-gated swaps need real traffic, and no failure has occurred to provide any. Running the upgrade in shadow beside the incumbent on live queries yields the delta without risk.
  Done when: with shadow on, 100 real recall calls log incumbent and candidate top-3 and a disagreement rate, with zero added hook latency beyond budget (bench_hooks green).

- **Ask-Class Autopsy Miner** — FEATURE — value 4 — effort M — risk low — category: meta-miss
  Why: the "how come you never…?" asks (T-3748, 3750, 3753, 3755, 3757, 3761, 3765) share a shape: a known-to-Sampo-or-obvious capability that was never measured. The ledger of user steers can be classified by what Sampo should have asked itself.
  Done when: `sampo autopsy` labels each past user ask with a miss class (unmeasured ceiling, absent gate, unused local model, unchecked UI) with at least 80% agreement against a hand-labelled sample of 20.

- **Pre-Ask Audit Per Capability Class** — FEATURE — value 4 — effort M — risk low — category: meta-miss
  Why: each miss class implies a standing question, such as "which local model could do this?", "what regresses silently?" or "what would the user have to say?". These should be asked of every new task at plan time, not after the user does.
  Done when: `fm plan` for a new task prints answers to the class questions, and a test shows a task touching a lexical lookup gets the "embedding available?" flag.

- **Local-Model Idle Map** — FEATURE — value 4 — effort S — risk low — category: meta-miss
  Why: the box holds qwen3-embedding:8b, bge-m3, nomic and nine generators, but only three embedding call sites exist. Unused installed capacity is itself a ceiling.
  Done when: `sampo models idle` lists each installed model with its last-used call site and flags those with none for 30 days alongside the decisions they could serve.

- **Ceiling Probes Run on Idle GPU Only** — PERFORMANCE — value 3 — effort S — risk low — category: meta-miss
  Why: the CPU goal is 10% at 100 agents, and the user already asked why CPU regressed. Probes must be free to the hot path or they become the next regression.
  Done when: probes run only from a scheduled, load-gated job and the CPU gate (T-3757) shows no change with probes enabled.

- **Wild: Sampo Night Shift** — FEATURE — value 5 — effort L — risk med — category: meta-miss
  Why: wild. A nightly loop runs the ceiling probes, the autopsy miner, the idle map and the shadow deltas, then leaves a one-page "what I upgraded and why" in the morning. Local models are free, so overnight compute costs no frontier tokens.
  Done when: after one run, a dated note under 10 KB lists each binding ceiling, the eval-gated swaps already merged through `fm ship` and each one's measured gain.

- **Wild: Counterfactual Replay of Past Misses** — FEATURE — value 4 — effort L — risk med — category: meta-miss
  Why: wild. Every user complaint is a test case. Replaying the pre-complaint state with the new gate or model shows whether Sampo would now have caught it unprompted, which scores "right the first time" over history.
  Done when: for 5 past asks, `sampo replay` reports caught/missed with the gate that caught it.

- **Wild: The User-Would-Say Predictor** — FEATURE — value 5 — effort L — risk med — category: meta-miss
  Why: wild. Train a small head (retrieval over past steers plus rerank) to predict which steer the user would issue about a diff, such as "empty grid slot" or "CPU regressed", and run it at close before showing the result.
  Done when: on held-out past steers, the predictor flags the right steer class in the top 3 for at least 50% of cases, and abstains on diffs with none.

- **Ceiling Retirement Rule** — CLEAN — value 3 — effort S — risk low — category: meta-miss
  Why: a ceiling whose probe stays flat for N runs should be marked "does not bind" with its measurement, so a stale ponytail note stops looking like unexamined debt.
  Done when: a probe flat across 5 runs flips its ledger row to "holds" with the last value and a date, and the row disappears from the doctor's warnings.

- **Ceiling Comments Linted at Write Time** — CLEAN — value 4 — effort S — risk low — category: meta-miss
  Why: new "if X starts to matter" notes should be impossible to land without a probe, or the ledger rots. This closes the loop at the source.
  Done when: a commit adding a ponytail comment with no probe id fails `fm check`, and the failure message names the probe format.

Next question: Which of the ceiling probes can run on real traffic alone with no synthetic paraphrase set, so that the first binding signal comes within a week?
Next question: When a bound ceiling's upgrade loses its eval, does Sampo record the loss so the same upgrade is not re-proposed, or retried only when a new model arrives?
