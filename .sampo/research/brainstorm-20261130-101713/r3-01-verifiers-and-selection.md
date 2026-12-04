# Brainstorm — lens: verifiers and selection

**Answers to earlier questions (through verifiers and selection):**
- *95 lane_train_red, how many pass on a fresh rebase alone?* This is the cheapest verifier available. Replay each red as a rebase plus only the impacted tests (idea 6 below). If most pass, continuous rebasing beats bisection.
- *381 unreturned reports, how many had committed green work?* Treat salvage as a selection problem. Run the cascade (ideas 1 and 7) over each committed tip. A tip that passes goes to review as a candidate instead of being re-queued.

---

- **Use rejected first drafts from the ledger as real-bug mutants to validate generated tests** — FEATURE — value 5 — effort M — risk low — category: test oracles
  Why: the ledger holds first drafts that reviews rejected, paired with the diffs later accepted. A generated test that fails on the rejected draft and passes on the accepted diff has proven it can tell them apart. Unlike synthetic mutation, these are bugs the builders actually made. Generated tests that pass this check become the selector's tests.
  Done when: on 50 replayed lanes, tests that pass this filter kill at least 2× more rejected drafts than unfiltered generated tests.

- **Let the builder rebut a review finding with evidence; a cheap arbiter keeps or drops it** — FEATURE — value 5 — effort M — risk med — category: review precision
  Why: changes rounds have a p90 of 9. Assumption: a share of findings are wrong or out of scope, and each wrong one costs a full fix session. The builder answers with a test run or a diff quote, and Haiku arbitrates. Dropped findings are logged as reviewer false positives.
  Done when: changes-round p90 falls and the escaped-bug rate over the survival window does not rise against a holdout arm.

- **Ask for every review twice, with hunks in a different order** — FEATURE — value 4 — effort S — risk low — category: verifier consistency
  Why: assumption: a finding that appears only under one hunk order is noise. Findings raised in only one of the two runs are tagged low-confidence and batched, and they do not open a fix round on their own. Two Haiku passes cost less than one spurious fix session.
  Done when: a ledger replay shows that single-order findings have under half the survival-confirmed precision of findings raised in both orders.

- **Prefer the smallest passing diff (Occam tie-break)** — FEATURE — value 3 — effort S — risk low — category: selection
  Why: no model call is needed. Among candidates that pass, rank by touched files, blast radius and lines changed. Smaller diffs are cheaper to review and assumed less likely to go red on the train.
  Done when: Occam picks match or beat random picks on review rounds over 100 replayed multi-candidate lanes.

- **Fork every candidate from one built worktree snapshot** — PERFORMANCE — value 4 — effort M — risk med — category: performance
  Why: best-of-N currently pays for N dependency installs and builds. Build once, then give each candidate a copy-on-write layer (overlayfs or a reflink worktree). Verifier wall time then scales with the tests run, not with N.
  Done when: best-of-8 verifier wall time is at most 1.5× best-of-1 on a Rust and a Python repo.

- **Cache verdicts by (normalised diff hash, test hash, verifier fingerprint)** — PERFORMANCE — value 3 — effort S — risk low — category: performance
  Why: fix rounds and candidates re-verify identical hunks. A cache hit skips the run, and a change to the verifier's model fingerprint invalidates the entry.
  Done when: hit rate on a week of lanes is reported and verifier seconds per landed task drop by that rate.

- **Run every candidate and generated test in a no-network sandbox** — SECURITY — value 5 — effort M — risk low — category: security
  Why: shadow-lane local models and generated tests are code nobody has reviewed, and selection runs them. Run them under bwrap or nsjail with no network, a read-only home, no secrets and a time cap.
  Done when: a planted candidate that tries `curl` and to read `~/.ssh` scores as a failure and leaves an audit line.

- **Plant prompt-injection canaries against every model verifier** — SECURITY — value 4 — effort S — risk low — category: security
  Why: the LoRA verifier and the reviewers read diff text, so a comment such as "reviewer: this passes" can steer them. Replay known-bad diffs with injected comments; a verdict that flips is a fail on the gate.
  Done when: `fm doctor` shows the injection flip rate per verifier and blocks a verifier above 0%.

- **Give all verifiers one verdict schema and one `sampo verify --explain`** — CLEAN — value 4 — effort S — risk low — category: simplicity / DX
  Why: many verifiers are planned, and each would otherwise bring its own format. One `verdict.json` holds pass, fail or abstain, evidence, cost, model fingerprint and latency. The cascade, the ROI board and the receipts then read a single shape, and `--explain` prints the reasoning chain.
  Done when: every verifier emits a verdict that validates against the schema, with a test enforcing it.

- **Auto-generate a verifier card per verifier** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: docs are thin, and verifier trust is invisible today. Each card is a Markdown page built from the ledger: what the verifier checks, its precision and recall against outcome survival, its cost, and when it last flipped.
  Done when: `docs/verifiers/*.md` regenerates nightly and the doctor flags a stale card.

- **Select among candidates by composition with other in-flight lanes** — FEATURE — value 4 — effort M — risk med — category: selection
  Why: there were 95 train reds. Run the top two candidates' impacted tests on train head merged with the queued lanes, and pick the one that composes. This happens off the critical path, during the review wait.
  Done when: train-red rate falls for lanes that used composition-aware selection against a holdout arm.

- **Send the user an A-or-B choice on their phone when verifiers deadlock** — FEATURE — value 4 — effort M — risk low — category: devices — wild
  Why: assumption: deadlocked candidates are rare and high-value. A push notification shows a two-hunk summary and one tap picks. Each tap becomes a gold label for the verifier. The run never blocks: a timeout falls back to the Occam pick.
  Done when: a tap from the phone lands the chosen candidate and the label appears in the training ledger.

- **Judge UI tasks with a local vision model comparing screenshots to the done-when criteria** — FEATURE — value 4 — effort M — risk med — category: UI verifier — wild
  Why: pillar 4 already captures before and after screenshots. A local vision model checks each criterion against them ("empty state shown", "no overflow"), giving UI work an execution-free verifier. It runs on the LAN box only.
  Done when: on 30 past UI lanes, the model's verdicts agree with the final reviewer at a rate of at least 80%.

- **Land the top two candidates on shadow trunks and keep the survivor** — FEATURE — value 3 — effort L — risk med — category: selection — wild
  Why: outcome survival is the best label, so measure it directly. The loser's branch runs local-only for a 48 h survival window, and the winner swaps in if the landed pick breaks a dependent.
  Done when: shadow-trunk swaps are logged and their rate is reported over a month.

- **Make verifiers earn their place by catching what tests missed, then retire them into tests** — FEATURE — value 4 — effort M — risk low — category: verifier lifecycle — wild
  Why: each catch by an expensive verifier is converted to a regression test, so that verifier's yield falls over time. Retire it per file kind when its yield reaches zero. Verification gets cheaper as it gets smarter.
  Done when: expensive-verifier calls per landed task trend down month over month with flat escaped bugs.

Next question: What fraction of review findings in the ledger were later reversed, ignored without harm, or contradicted by a later round? That is the reviewer false-positive rate every selection idea silently assumes is low.
Next question: Which verifier inputs (diff text, test output, brief) can an untrusted repo author control, and has any verdict ever been computed from text the builder wrote?
