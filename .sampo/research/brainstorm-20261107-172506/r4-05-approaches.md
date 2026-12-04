# Brainstorm — lens: approaches

- **Echo the ask back before work starts** — FEATURE — value 5 — effort S — risk low — category: intake
  Why: the user keeps having to correct misunderstandings ("I shouldn't even need to say that"), and the pack shows no check that the ask was understood. A local model paraphrases the ask into a one-line contract. bge-m3 embeds both texts and compares them. Low similarity, or a clause with no counterpart (the multi-part ask problem), holds the work for a rewrite instead of building on a misreading. Trade-off: it only catches drift between ask and plan, not a wrong reading shared by both.
  Done when: on 20 replayed past asks with a known dropped clause, the check flags at least 80% and clears at least 90% of the clean ones.

- **Return conformal label sets from every classifier** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the pack has abstain thresholds but no guarantee behind them. Calibrate on closed briefs so each decider returns a set of labels with 90% coverage. A singleton means act, and a multi-label set means escalate to the next cascade stage or ask. This replaces hand-tuned margins, and the abstain rate becomes a measured property per project. Trade-off: it needs a calibration split, which small projects lack, so they fall back to the kNN oracle.
  Done when: on held-out briefs, empirical set coverage is within 3 points of target, and `sampo louhi models` prints the singleton rate.

- **Require plans to cite retrieved evidence per section** — FEATURE — value 4 — effort M — risk med — category: feed-forward
  Why: quality today comes from critics after drafting. Instead, the plan template has slots (approach, risks, done-when) that each need an id of a retrieved lesson, steer or analogous brief, or an explicit "none found". A parser rejects uncited slots deterministically. Trade-off: it forces citations, not understanding, so pair it with the echo check above.
  Done when: a plan with an uncited risks slot fails the plan lint, and a fully cited plan passes.

- **Interleave lexical and semantic results and credit what gets used** — PERFORMANCE — value 4 — effort M — risk low — category: retrieval
  Why: nothing measures whether the BM25 ceilings bind. Team-draft interleaving shows a mix of both rankers' results and credits the ranker whose injected note the session later opened or cited. Labels come free from normal use, with no A/B split and no user effort. It beats offline benches because it uses real queries. Trade-off: it needs a session-usage signal, which is noisy at low volume.
  Done when: after N sessions, `sampo doctor` prints a per-corpus win rate with a confidence interval.

- **Run a critic canary that plants known flaws** — SECURITY — value 4 — effort S — risk low — category: critic trust
  Why: precision tracking is already proposed, but a critic's silence is only meaningful if it can see. Before trusting a critic's pass, nightly runs plant a known defect (an empty grid slot, an uncited claim) and require detection. A critic below 70% recall loses its gating power. Trade-off: it covers only defect classes someone thought to plant.
  Done when: a deliberately blinded critic is demoted automatically in a test.

- **Wake the model broker by socket and let it exit when idle** — PERFORMANCE — value 4 — effort M — risk med — category: CPU
  Why: the goal is 10% CPU at about 100 agents, and a resident broker costs CPU even when idle. systemd socket activation, or a lazy-spawn fallback, starts it on the first embed or rerank call and exits it after N idle seconds. Call coalescing is already proposed, so this covers the zero-load side. Trade-off: the first call after idle pays a cold start, and hooks must fall back to lexical during it.
  Done when: idle broker CPU is 0 and the first-call fallback stays inside the hook budget.

- **Ablate each pipeline stage nightly, leaving one out at a time** — CLEAN — value 3 — effort M — risk low — category: pipeline hygiene
  Why: a DAG with free-arm baselines is proposed, but nothing prunes stages. Replay closed tasks with each stage removed and report the quality delta and token cost. A stage with no measurable delta gets a retire task, which fits the user's repeated "doing less" and simplicity steers.
  Done when: the report lists every stage with its delta and flags at least one candidate on seeded data.

- **Add `sampo why <note>` to explain any injected context** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: developers and the user can't tell why a lesson was injected or skipped. The verb prints the query, the candidates, each stage's score, the budget cut and the tier that served it, replayed from a per-turn trace kept to a few hundred bytes.
  Done when: a known injection is reproduced with identical rankings.

- **Spend local samples adaptively by sequential halving** — PERFORMANCE — value 3 — effort M — risk low — category: test-time compute
  Why: fixed three-vote self-consistency wastes GPU on easy jobs and under-samples hard ones. Draw one sample, then stop if a verifier passes, or add samples up to a cap. This is the cheapest way to improve quality using free local compute.
  Done when: average samples per job falls with no drop in pass rate on a fixed set.

- **Add an air-gap lane** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the constraint is clean degradation without Ollama, and the privacy lens needs proof that nothing leaves the box. One CI lane runs the retrieval and decider suites in a network-less namespace (`unshare -n`) and also with Ollama stopped, asserting identical typed fallbacks and no outbound sockets.
  Done when: the lane is green and fails if any module opens a non-loopback connection.

- **Cluster ceiling notes to find the one fix that clears many** — FEATURE — value 3 — effort M — risk low — category: meta-miss — wild
  Why: assumption: the ponytail notes repeat themes ("synonyms", "scale", "cache"). Embed the notes themselves, cluster them, and rank clusters by how many notes one upgrade (say, a shared vector store) would retire. That prioritizes the meta-miss by leverage.
  Done when: the report lists clusters with their note counts and a proposed single upgrade for each.

- **Pick the layout nearest the reference by sampling** — FEATURE — value 3 — effort L — risk med — category: UI quality — wild
  Why: the user caught an empty grid slot by eye. Generate several cheap candidate layouts locally, render them, and use an image embedder (assumption: a local VLM or CLIP-class embedder exists) to pick the one closest to the reference. Geometry lint runs first.
  Done when: on three past UI tasks, the chosen candidate scores better than the median candidate on lint plus similarity.

- **Test whether classifier decisions survive rewording** — FEATURE — value 3 — effort S — risk low — category: confidence — wild
  Why: it gives a model-free confidence signal. Generate 5 paraphrases or reorderings of each ask locally, and if the decider's label flips across them, treat the case as abstain. It costs only free local tokens.
  Done when: on a labeled set, flip-rate predicts errors better than raw margin alone, in AUROC.

- **Run a steer court when a rule already exists** — FIX — value 4 — effort M — risk low — category: meta-miss — wild
  Why: the user repeats steers (UI QA, CPU), which suggests earlier rules existed but weren't enforced. When a steer is stored, retrieve the nearest existing rules. If one covers it, the finding is "enforcement failed", so file a task for the missing check instead of a duplicate rule.
  Done when: replaying the 2026-11-07 UI steer finds its nearest prior rule and files an enforcement task.

Next question: Which of the user's repeated steers had an older rule that already covered them, and what stopped that rule from firing?
Next question: Does the session leave a usage signal (opened or cited notes) that is reliable enough to credit a ranker without labels?
