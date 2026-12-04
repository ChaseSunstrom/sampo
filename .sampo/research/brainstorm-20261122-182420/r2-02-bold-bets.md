# Brainstorm — lens: bold bets

Earlier answer: the no-lead harness should target hand closes first. About 49 lanes are stuck there today, and the refusals (missing audit lines, a bare-file docs-impact, a missing smoke target) are all deterministic.

The list is saturated on mechanisms. Tokens per lane stayed flat across dozens of cost fixes, so the missing piece is causal measurement. Ideas 1-3 are about that, and the rest are second-order combinations.

- **Ship every pipeline change as a randomized experiment** — FEATURE — value 5 — effort M — risk low — category: measurement
  Why: lead −5%, builder +2%, reviewer +3% against a week ago after dozens of cost fixes, so nobody can tell which changes helped. It replaces merge-and-hope with a flag per change, hashed assignment of lanes to arms, and auto-keep or auto-revert on tokens, rounds and done→landed time.
  Done when: one past cost fix is rerun as a 50/50 split over 100 lanes and `sampo exp report` prints an arm delta with a confidence interval.

- **Hold out 5% of lanes per stage to price each stage** — FEATURE — value 5 — effort M — risk med — category: measurement
  Why: assumption: some of the 7 review lenses, the rival read, and the plan-gate wording checks cost more than the defects they catch. A random 5% of lanes skip one stage, and escaped defects are counted from post-merge reds and reverts.
  Done when: each stage has a measured "defects caught per 100k tokens" line, and the lowest one is removed or made opt-in.

- **Run the orchestrator as a pinned release with a staging twin** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: a reviewer parse bug lost every pilot verdict for hours because pipeline code lands onto the pipeline that is running it. Production runs the last release tag, and a staging instance on trunk-minus-N processes shadow copies of real lanes. Promotion needs verdict-rate and land-rate parity.
  Done when: a deliberately broken parser commit is caught in staging and never reaches the production pipeline.

- **Key test results by each test's observed file footprint** — PERFORMANCE — value 5 — effort M — risk med — category: test CPU
  Why: 69.5 CPU-s per lane at 15.5/16 load, and a tree hash changes on every lane. Record which files each test imports or reads, hash those files, and skip tests whose footprint is unchanged, as Bazel does. It replaces "run the suite" with "run the invalidated tests".
  Done when: median test CPU per landed lane falls below 10 CPU-s, with zero missed reds on 200 replayed lanes.

- **Remove Bash from builders and give them a typed lane SDK over MCP** — SECURITY — value 4 — effort L — risk high — category: architecture
  Why: the credential-guard follow-ups (T-6019, T-5987) and parse-or-refuse debates exist because the guard parses shell strings. Typed tools (read symbol, patch symbol, run verify, record evidence) make evidence automatic, shrink tool-schema context, and need no AST guard. Assumption: it works under both Claude Code and headless via MCP.
  Done when: 20 builder lanes land with the Bash tool removed, and the Ward's denial count for builders is zero.

- **Rebase conflicts by replaying the builder's structured edit log** — FEATURE — value 4 — effort L — risk med — category: land
  Why: 18 resolver give-ups today. It depends on the lane SDK, which records edits as ops, so a conflicted lane re-applies its ops on the new trunk and the model only touches ops that no longer apply.
  Done when: 80% of lanes that previously needed a resolver rebase with no model call.

- **Replace the self-reported "Choice NN%" with a calibrated prediction from history** — FEATURE — value 3 — effort M — risk low — category: planning
  Why: the rival-read trigger (<80%) relies on the lead's own confidence, which is uncalibrated. Predict rounds and one-shot probability from brief size, files touched, hot-file overlap and approach kind, trained on the 390 lanes a week.
  Done when: the predicted first-pass rate is within 5 points of observed across deciles on a held-out week.

- **Give reviewers a behavior delta instead of a diff** — FEATURE — value 4 — effort L — risk med — category: review
  Why: reviewers use 293k tokens a lane, and the 1.64 rounds suggest findings come from the reviewer reconstructing behavior from text. Feed them public-API changes, per-test trace diffs and changed call edges. The diff stays on request.
  Done when: reviewer tokens per lane fall by at least 50% at equal recall on 30 planted-defect lanes.

- **Share a fleet-wide, hash-addressed reading room** — PERFORMANCE — value 4 — effort M — risk low — category: tokens
  Why: builders use 778k tokens a lane, and 100 agents likely re-read the same hot files. Serve compact file and symbol views keyed by blob hash from one shared cache. Assumption: measured repeated-read share is high.
  Done when: the repeated-read share of builder input tokens is measured, then drops by at least 40%.

- **Dial the lead's effort per turn** — PERFORMANCE — value 3 — effort S — risk med — category: lead cost
  Why: 4,686 lead turns a day at extra-high effort, mostly relaying, polling and hand closes. Assumption: effort or model can be switched per turn in both Claude Code and headless runs.
  Done when: routine-turn thinking tokens fall by at least 70% with no rise in steers per day.

- **Wild: rebuild the pipeline as an incremental-computation graph** — FEATURE — value 5 — effort L — risk high — category: architecture
  Why: wild. Each artifact (brief, verdict, evidence, close fields) becomes a memoized cell over (tree hash, brief hash, lens version), as in Salsa or Nix. It replaces stage ordering and ad-hoc re-judging, which is the cause of the ship's 66 minutes of re-judging the same 20 commits.
  Done when: a ship after a no-op trunk change recomputes zero cells and finishes in under 2 minutes.

- **Wild: replace the rival read with cheap parallel trials of both interpretations** — FEATURE — value 3 — effort M — risk med — category: planning
  Why: wild. Today a Choice <80% triggers a cold model read whose dissent the lead resolves, which costs turns. Launch both readings as small lanes and let each lane's verify command and the acceptance criteria pick the winner.
  Done when: rival-read lead turns go to zero, and the cost of the losing trial stays below the cost of the read plus its resolution turns.

- **Wild: evolve the brief dialect by tournament** — FEATURE — value 4 — effort M — risk low — category: first-pass
  Why: wild. Briefs ≤8k chars land first time 93% of the time and >16k chars 48%, so format clearly matters. Mutate section order, wording and examples on low-risk lanes, using the experiment platform in idea 1 as the harness.
  Done when: a mutated dialect beats the control on first-pass rate and tokens over 200 lanes.

Next question: which of the 49 hand-closed lanes and 18 resolver give-ups would the experiment and holdout platform have prevented, and what is the smallest arm that would show it?
Next question: how much of builder tokens is exploration versus editing versus verify, measured per turn, so the lane SDK and the reading room can be sized against the real split?
