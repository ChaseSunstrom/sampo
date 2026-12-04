# Brainstorm — lens: deepen: feed-forward quality

- **Compile every steer into an executable pre-close check** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: ~50 standing steers exist as prose and `fm decide --check` stores only some; the user's "I shouldn't even need to say that" (UI flaw, CPU regression) shows steers don't bind future work. Merges "steer-to-rubric compiler" and "retrieve past steers as rubric" into one pipeline: steer → classify check type (command / diff-pattern / critic question) → store with a trigger embedding → at close, retrieve top-k by diff+ask embedding, rerank, run.
  Done when: replaying the 2026-11-07 UI-grid and CPU steers against the pre-fix diffs makes the compiled checks fail each diff, with zero model calls for command-type checks.

- **Build a Pre-Show Gauntlet with a cascade** — FEATURE — value 5 — effort L — risk med — category: feed-forward
  Why: reviewer runs once at close; nothing checks output before the user sees it. Order: free deterministic checks, then a local 9B critic panel (layout, tone, claims-vs-evidence), escalating to a frontier critic only on low confidence or disagreement. Frontier tokens are scarce, and local calls are free.
  Done when: a seeded-flaw corpus of 20 diffs shows ≥80% flagged pre-show with frontier critic calls on <25% of runs.

- **Run a backtest exam on the user's correction history** — FEATURE — value 5 — effort M — risk low — category: eval
  Why: the pack's "replay corrections" ideas have no measure. Build the exam first: each past steer/re-ask is a case (the state before the correction, the correction as ground truth). Gate every other feed-forward feature on its catch-rate here, and make it the one number deciding promotion. Held-out split per the existing exam rules.
  Done when: `sampo exam backtest` prints catch-rate, false-alarm rate and tokens per feature, and a feature under baseline can't be enabled by default.

- **Predict the correction and show it as a diff-time preview** — FEATURE — value 4 — effort M — risk med — category: feed-forward
  Why: a retrieval-augmented classifier over (artifact-kind, ask, diff) → likely correction class, using nearest past corrections plus a reranker. It shows at most one line, "likely objection: empty grid slot", and only when calibrated confidence passes a threshold. Abstention is the default.
  Done when: precision ≥70% at the shipped threshold on the backtest, and the line shows on <15% of closes.

- **Verify tests by mutation before trusting them** — FEATURE — value 4 — effort M — risk low — category: test-quality
  Why: red-first tests prove failure, not that they'd catch a variant. Mutate the fix (flip a comparison, drop a branch) in a sandbox; if tests stay green, flag a weak oracle. Costs CPU only, so it runs on changed lines only and in a lane, respecting the CPU gate.
  Done when: a planted weak test (asserting only "no exception") is flagged, and the pass adds <5 s median on a typical task.

- **Write the oracle blind, then compare** — FEATURE — value 4 — effort M — risk med — category: test-quality
  Why: tests written after the fix inherit its assumptions. A local model writes acceptance checks from the ask text alone, before the diff is visible; they run against the result, and disagreements go to the reviewer as the highest-signal findings. Pairs with "reconstruct the ask from the diff": if the reconstruction drifts from the original ask, the work drifted.
  Done when: on 10 closed tasks with known later corrections, blind oracle or ask-reconstruction drift flags ≥4 of them.

- **Lint the ceiling comments into live measures** — FEATURE — value 4 — effort M — risk low — category: meta
  Why: the pack's meta-miss. Scan for "if synonyms start to matter" ponytail notes; each gets a metric (e.g., recall misses where a gold lesson shares no stem) computed on the task history. When the measure binds, a task is filed automatically with the evidence. This is what would have fired the embeddings upgrade without the user asking.
  Done when: all ≥10 ponytail notes list a measure in `sampo doctor`, and a synthetic binding case files one task.

- **Screenshot vs reference visual critic** — FEATURE — value 4 — effort L — risk med — category: ui-qa
  Why: the user caught the empty grid slot and earlier said the pane looks crowded and lacks real visualizations. Use a local VLM (if installed) plus deterministic geometry checks (empty cells, overflow, contrast), comparing against the reference image when one exists. Degrades to geometry-only without a GPU.
  Done when: the T-3755 empty-slot case is flagged by the geometry check alone, and the VLM pass runs only when a reference is attached.

- **Self-consistency votes on risky decisions only** — FEATURE — value 3 — effort S — risk low — category: decisions
  Why: intake type/tier and routing are single-shot. Sample 3 local runs; disagreement lowers confidence, triggers abstain or escalation, and is logged as a "contested" flag. Free local compute buys calibration.
  Done when: contested decisions have measurably lower accuracy on the backtest than unanimous ones, justifying the flag.

- **Wild: a user-voice twin that objects before the user can** — FEATURE — value 5 — effort L — risk high — category: feed-forward
  Why: wild. A reviewer sees only the user's own past messages (embedded, retrieved by relevance to the diff) as its sole rubric, speaks in their register ("I shouldn't even need to say this"), and gets one objection per close. It has an off switch and never blocks, only advises. It is judged on the backtest, with a check that it quotes a real prior message.
  Done when: every objection cites a retrievable past user message, and its precision on the backtest beats the generic reviewer's.

- **Wild: a surprise detector in embedding space** — FEATURE — value 3 — effort M — risk low — category: anomaly
  Why: wild. Embed each finished artifact (diff summary, UI description, plan). If it lies far from every previously accepted artifact of its kind, or near ones that drew corrections, say "this is unlike anything you've accepted", since novel work is where first-time misses cluster.
  Done when: on the backtest, high-surprise artifacts have ≥2× the correction rate of low-surprise ones.

- **Wild: a nightly quiet-miss report from the idle GPU** — FEATURE — value 3 — effort M — risk low — category: meta
  Why: wild. While the user is away, a local model replays the day's closes through the gauntlet and the user-voice twin, then writes a ≤1 KB "things you would have said tomorrow" note, filed as tasks. It turns idle free compute into feed-forward, and a week of silence quiets it automatically.
  Done when: running overnight on one day's closes produces a note under 1 KB, and each item links its evidence.

- **Close with a "caught before you saw it" ledger** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: feed-forward is invisible when it works, so the user can't tell it's earning anything. One line at close counts pre-show catches by source (steer check, critic, mutation, blind oracle). It also feeds the backtest as ground truth for a never-seen miss.
  Done when: a close with 2 pre-show catches prints exactly one line naming both, and a close with none prints nothing.

Next question: which of the user's past corrections were about *taste* (not checkable by any rule), and does a retrieval-based twin beat a rubric on those, or should taste misses stay out of scope?
Next question: what is the cost of a false alarm to this user (interruption, lost trust), and how many per week before they'd turn the gauntlet off?
