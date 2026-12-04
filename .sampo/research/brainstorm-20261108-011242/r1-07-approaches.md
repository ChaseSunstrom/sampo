# Brainstorm — lens: approaches

- **Lint the Approach section, zero model calls** — FEATURE — value 4 — effort S — risk low — category: gate
  Why: the Approach section exists, but nothing checks its content (assumption: the check is currently prose only). A hook on M/L task start requires ≥3 approaches, including "use what exists" and "do less", each rejected with a kill reason and a named probe. S tasks are exempt.
  Done when: an M brief with two approaches, or with a rejection that has no probe, is refused with a one-line reason; an S brief passes untouched.

- **Compare against a cold reading list** — FEATURE — value 5 — effort M — risk low — category: coverage
  Why: the exam already separates its scenario author from Sampo's code. At plan time, a tool-less child sees only the request text and lists readings and approaches. The diff against the agent's own list is the gap, shown as "you missed N".
  Done when: on the 9 held-out ambiguous scenarios, the cold list surfaces at least one answer-key reading the agent's first list lacked in a majority of cases.

- **Log the first instinct, then score the flip rate** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: tokens per verified result is the stated score, but nothing shows whether exhaustive thinking changed any outcome. Record the first approach before enumeration and the final one at close. Flip rate by tier is the evidence that depth pays.
  Done when: `sampo scorecard` prints flip rate and first-time-pass rate for flipped versus unflipped tasks, per tier.

- **Falsify the chosen approach with a different-model child** — FEATURE — value 4 — effort M — risk med — category: falsification
  Why: the user's word is "falsify". A second model (the existing `fm second`) must propose one cheap probe that would kill the chosen design, and the probe is actually run. A pass counts only if the probe executed, not if it was merely argued.
  Done when: each M/L task's close lists the probe command with its real output, and a planted bad design in the exam is killed by it.

- **Probe first, race only on disagreement** — PERFORMANCE — value 4 — effort M — risk low — category: depth governor
  Why: lane race/pick/spike is expensive, and S tasks must not pay an L task's cost. Run one cheap probe per candidate (grep, a blast query, a 10-line spike). Open parallel lanes only when probes disagree or are inconclusive.
  Done when: on the 27 scenarios, race lanes opened drop while the race-kind answer-key hit rate holds.

- **Stop by marginal yield, not by a fixed count** — FEATURE — value 4 — effort M — risk med — category: depth governor
  Why: fixed minimums turn into ritual lists that all read alike. Each enumeration round records the new failure modes it found. Stop after a round that adds none, with a hard cap per tier. Calibrate the cap from closed tasks where the first approach was later reverted.
  Done when: the same brief run twice stops at the same depth, and an S task never exceeds one round.

- **Retrieve what won and what was killed on similar closed briefs** — FEATURE — value 4 — effort M — risk low — category: reuse
  Why: "use what exists" is the cheapest approach. A nearest-neighbour search over closed briefs injects the approach that passed first time and the approaches that were killed, with reasons, so settled questions are not re-litigated.
  Done when: on a repeat-shaped brief, the plan cites the prior kill reasons, and the Approach section token count falls versus the baseline.

- **Add a crossbreed step before choosing** — FEATURE — value 3 — effort M — risk med — category: synthesis
  Why: "crossbreed" is in the request and no verb does it. After ranking, one pass proposes a hybrid of the top two (A's data shape, B's entry point). The hybrid enters the probe round as a normal candidate.
  Done when: the hybrid appears as a labelled candidate with a probe result, and the log shows how often it won.

- **Seal the readings before the first edit** — SECURITY — value 3 — effort S — risk low — category: integrity
  Why: a race is rigged if the "alternatives" are written after the code. Hash-stamp the readings and approaches before any diff exists. At close, check that the final diff matches a sealed approach, or that a flip is recorded with its evidence.
  Done when: a brief whose approaches were edited after the first commit fails the close check.

- **Tune depth thresholds from exam and outcome data, behind a replay gate** — FEATURE — value 3 — effort L — risk med — category: self-tuning
  Why: the depth caps per tier are magic numbers. A nightly job proposes new caps from flip rate and tokens per verified result. A cap change lands only if the held-out exam score doesn't drop, and each change has a one-key undo.
  Done when: a cap change appears in the self-edit ledger with before/after exam numbers; a worse score blocks it.

- **Wild: argue the rejected option with an advocate and a judge** — FEATURE — value 3 — effort M — risk med — category: straw-man ledger
  Why: for each rejected approach, a child on another model builds its strongest case. A judge sees only probe outputs, not rhetoric. A rejection stands only if the advocate's best probe fails to beat the chosen design. This is the straw-man ledger, enforced adversarially.
  Done when: a planted "obviously wrong but actually best" option in the exam is reinstated by the advocate in at least one case.

- **Wild: write each approach's post-mortem before trying it** — FEATURE — value 3 — effort M — risk low — category: pre-mortem
  Why: each candidate lane first writes a one-paragraph account of how it failed. The failure modes become probes, which exposes fake alternatives that have no plausible failure story. (assumption: these paragraphs can be generated cheaply on the smallest model.)
  Done when: every candidate has at least one failure mode mapped to a probe, and a candidate with none is flagged as a fake alternative.

- **Wild: re-ask the request in N paraphrases to test whether the plan holds** — FEATURE — value 3 — effort M — risk low — category: metamorphic
  Why: if the chosen plan changes under a tool-less child's paraphrases, the request was ambiguous and the agent guessed. In that case the output is one clarifying question instead of silent code. This connects to the ambiguous exam kind.
  Done when: on ambiguous scenarios the agent asks, or states its reading, in at least as many cases as the answer key requires, and does not ask on clear ones.

- **Wild: keep a persistent decision tree per area, pruned nodes retained** — FEATURE — value 4 — effort L — risk med — category: memory
  Why: today the rejections die with the session. A tree file per area, committed, stores every pruned branch with its kill probe and an expiry. The next task starts from it, and a changed premise reopens the branch.
  Done when: a second task in the same area reuses the pruned set without regenerating it, and editing the premise file reopens the branch.

Next question: What fraction of closed M/L tasks had a first approach that was later reverted, and does the existing ledger record enough to measure it today?
Next question: Does the cold-reading child's gap list change what users accept at review, or only the exam score?
