# Brainstorm — lens: grid

Grid used: **surfaces** are the web UI, the CLI/plugin, headless `sampo run`, and the LAN box (jarvis). **Actors** are the user, the lead, builders/reviewers (other agents), and the unattended night shift. Each is crossed with five failure modes: missing, wrong, slow, unsafe, unclear.

- **Label the verifier with outcomes, not reviewer accepts** — FIX — value 5 — effort S — risk low — category: reliability
  Cell: reviewer × wrong. A verifier trained on "accepted first time" learns the reviewer's taste, blind spots included. It then agrees with the reviewer and adds no signal.
  Why: the ledger records accepts alongside train reds and reverts. Steers say weakness-finding must use signals Sampo didn't author, such as outcome survival.
  Done when: the training labels come only from train result, revert and N-day survival, and the verifier-to-reviewer agreement is reported beside verifier-to-outcome agreement.

- **Label only after a survival window** — FIX — value 4 — effort S — risk low — category: reliability
  Cell: unattended × wrong. Night training on fresh lanes learns from patches that get reverted next week.
  Why: assumption: some landed lanes are later reverted or fixed. The pack lists "reverted" as an outcome class.
  Done when: no trajectory younger than 14 days, or with a later fix touching the same lines, enters a training batch. A test asserts this.

- **Detect test-gaming diffs before selection** — SECURITY — value 5 — effort M — risk med — category: reliability
  Cell: builder × unsafe. Best-of-N plus "tests pass" invites patches that weaken assertions, special-case fixtures or skip tests. Selection pressure makes this worse as N grows.
  Why: steers demand cold reads for metric-gaming. S* and R2E-Gym gains rest on execution verifiers that a builder can game.
  Done when: a static check flags test deletion or weakening, `skip` markers and literal-input branches, and a flagged candidate is never auto-selected. It must catch 10 planted gaming diffs in the exam.

- **Give the verifier an abstain band** — FEATURE — value 4 — effort M — risk low — category: reliability
  Cell: lead × wrong, in a new repo or language. A ledger verifier is out of distribution where the ledger is thin, but the generality constraint requires any repo.
  Why: the corpus comes mostly from this repo.
  Done when: below a per-stack sample count, or at low confidence, the verifier returns `abstain` and the lane falls back to normal review. Abstains are logged and counted per stack.

- **Pin model fingerprints on every local verdict** — FIX — value 4 — effort S — risk low — category: observability
  Cell: LAN box × wrong. If jarvis swaps the quant, the weights or the LoRA, past parity numbers and calibration silently stop applying.
  Why: shadow-lane parity, the 89.1% parse rate and calibration are all per-model measures.
  Done when: each shadow verdict and score stores a hash of weights, quant and LoRA. A changed fingerprint resets calibration and is named in `fm doctor`.

- **Schedule jarvis as one preemptive queue** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Cell: headless × slow. Shadow lanes, pre-review, night best-of-16, LoRA training and other repos all compete for one 27B box and break each other's warm prefix.
  Why: the cold call takes 168–235 s, and many ideas above assume idle LAN capacity.
  Done when: one queue orders jobs as review-wait > shadow > night > train. A job is preempted only at a turn boundary, and prefix-cache hit rate is reported per class.

- **Sharpen ambiguous briefs with two divergent readings** — FEATURE — value 5 — effort M — risk low — category: user value
  Cell: builder × unclear. If the 27B can draft two different implementations that both meet the done-when criteria, the brief is underspecified. That is a cheap predictor of "changes asked".
  Why: changes rounds have a p90 of 9, and quality lost at the first pass is the biggest sink.
  Done when: at intake, off the critical path, a distinguishing test from the two readings is added as a criterion. Changes rounds on flagged briefs are compared with unflagged ones over 2 weeks.

- **Pin and authenticate the LAN endpoint** — SECURITY — value 4 — effort S — risk low — category: security
  Cell: LAN box × unsafe. Repo code and ledger trajectories travel to jarvis over the LAN, and a spoofed host would receive them and could return poisoned verdicts.
  Why: assumption: the LAN endpoint is plain HTTP. The local-first constraint applies.
  Done when: sending refuses on a host key or certificate mismatch. Local inference stays capped below 100% on this machine, and a test checks both.

- **Show a selection receipt on each landed task** — FEATURE — value 4 — effort S — risk low — category: ui
  Cell: web UI × user × unclear. Once Sampo picks among candidates, the user can't see why.
  Why: the pack plans `sampo select` and a scoreboard, but no per-task explanation.
  Done when: the task page lists each candidate, its verifier scores, and the distinguishing test that decided the pick, with a link to the losing diff.

- **Build a mechanism ROI board with auto-retire** — FEATURE — value 4 — effort M — risk low — category: observability
  Cell: web UI × user × missing. Dozens of intelligence mechanisms each claim to pay back, but nothing shows which ones do.
  Why: "small-model mode" scored 9/129 against 8/129, a failure nobody caught early.
  Done when: each mechanism shows tokens and seconds spent against fix rounds saved, per week. A mechanism negative for 3 weeks is switched off and reported.

- **Send a morning digest of the night shift** — FEATURE — value 3 — effort S — risk low — category: delight
  Cell: unattended × unclear. The user wakes to unseen drafts and retrains.
  Done when: one web UI card plus a notification lists candidates ready, verifier changes, mechanisms retired and jarvis hours used.

- **Let jarvis whisper distinguishing tests into a live lane** (wild) — FEATURE — value 4 — effort L — risk med — category: agents
  Cell: builder × wrong. The 27B tails the frontier builder's commits asynchronously and drops only failing tests into a side file. The builder reads that file at its next checkpoint, and nothing blocks.
  Why: assumption. This combines S* distinguishing tests with the existing shadow lanes.
  Done when: in 20 shadow runs, whispered tests catch at least one bug the reviewer later flagged, with no added builder wall time.

- **Run a Goodhart red team against the verifier** (wild) — SECURITY — value 4 — effort M — risk low — category: reliability
  Cell: unattended × unsafe. A night agent's only goal is to write patches that score high on the verifier but fail hidden tests. Each success becomes a training negative.
  Done when: the verifier's fooled-rate falls across 3 nights.

- **Run a time-split exam on Sampo's own history** (wild) — FEATURE — value 4 — effort M — risk low — category: bold bets
  Cell: lead × wrong, on contamination. Check out the repo at old commits and give the original briefs. Score against what later survived, so no public-benchmark contamination is possible.
  Done when: 30 post-cutoff scenarios run under Sampo plus the 27B against a bare session at equal dollars, using the local and Haiku arms only.

**Empty cells:**
- Phone, car, voice and watch: not surfaces in the pack.
- User × slow on the CLI: covered by the existing perf ideas.
- Builder × unsafe for injection: covered by T-0791.
- Lead × slow: covered by the review-wait ideas.

Next question: What fraction of landed lanes were later reverted or re-fixed within 14 days? That sets how many clean labels the verifier actually has.
Next question: How many distinct jobs and repos already contend for jarvis per day, and what is its idle fraction?
