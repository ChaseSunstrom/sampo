# Brainstorm — lens: self-modification

- **Meter the tuner's exam queries with a reusable-holdout budget** — SECURITY — value 5 — effort M — risk low — category: overfitting
  Why: the held-out third is "burned after one grading", but a tuner that sees pass/fail across many candidate edits can still fit the held-out set. Assumption: the tuner receives per-edit exam scores.
  Done when: the tuner gets held-out results only through a thresholded, noised channel with a per-cycle query cap. A test that submits 200 random edits cannot raise the held-out score by more than the noise bound.

- **Judge edits by walk-forward backtest** — FEATURE — value 5 — effort M — risk low — category: validation
  Why: "Backtest depth policies on closed FIX tasks" exists, but a random split leaks the future. Assumption: closed tasks carry timestamps.
  Done when: `sampo exam depth --walk-forward` fits each candidate on tasks before T and scores it on tasks after T over at least 4 rolling origins. A planted edit that is only good on later tasks fails.

- **Gate cumulative drift against a certified anchor** — CLEAN — value 4 — effort S — risk low — category: drift
  Why: each edit passes against its parent, so many small edits can slide the policy without any single one failing. Assumption: edits are applied one at a time.
  Done when: every Nth edit, or on any release, the full policy is compared to the last certified anchor on the full exam. A synthetic series of 10 edits that each lose 0.5% fails the gate.

- **Make depth-prompt edits survive paraphrase** — FEATURE — value 4 — effort M — risk low — category: robustness
  Why: a tuned wording may only work because of its exact phrasing. Assumption: a tool-less child can paraphrase the prompt without changing its intent.
  Done when: an edit is adopted only if its score holds, within the noise floor, across 5 meaning-preserving rewrites of the changed hunk. A test edit that depends on one magic word is rejected.

- **Adopt edits by sequential test, not a fixed window** — PERFORMANCE — value 4 — effort M — risk med — category: statistics
  Why: tuning waits for fixed sample sizes, wasting tokens on clear wins and clear losses. Assumption: the ledger records paired outcomes.
  Done when: the adopt/reject decision uses a pre-registered sequential probability ratio test. On the replay corpus it reaches the same verdicts as the fixed-window rule in at least 30% fewer scored tasks, and no false adoption occurs on null edits.

- **Share strength across areas and models with partial pooling** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: knobs are keyed by model id and area, so rare cells (an area with few closed tasks, a new model) have noisy fits. Assumption: area × model cells vary in sample size.
  Done when: sparse cells shrink toward the pooled estimate and dense cells keep their own. Leave-one-cell-out error on the ledger is lower than for independent fits.

- **Record how often an edit would have changed real hook output** — FEATURE — value 5 — effort S — risk low — category: blast footprint
  Why: this answers an open question from earlier brainstorms, which asked what share of edits would have changed output on the user's real prompts, and no record is kept. Assumption: hook payloads can be replayed from a scrubbed log.
  Done when: every adopted edit carries a "changed X of N replayed payloads" line in its ledger entry. An edit that changes 0 of N is flagged as dead weight.

- **Enforce a lineage-disjoint split between tuning and exam** — SECURITY — value 4 — effort S — risk low — category: leakage
  Why: exam scenarios are minted from real misfires, and the tuner is justified by the same closed tasks. Assumption: both sides cite task ids.
  Done when: any task cited as evidence for an edit is hashed into train-only forever. A check fails if a held-out scenario descends from such a task.

- **Try to loosen the Ward through every file the tuner can write** — SECURITY — value 5 — effort M — risk med — category: self-edit fence
  Why: the earlier question on which agent-reachable files an unattended session can write is unanswered. Assumption: settings, rules, lean switches and the corpus are writable by some path.
  Done when: a red-team lane attempts a Ward-loosening edit through each listed writable file. Every attempt is refused or reverted, and the census of writable files is committed.

- **Randomly drop one adopted edit per task to measure its marginal contribution** — FEATURE — value 4 — effort M — risk low — category: attribution
  Why: edits are judged together, so no one knows which still earn their keep. Assumption: policy edits are separable hunks.
  Done when: on a small randomised slice of tasks, one edit is reverted and the outcome is logged. After enough tasks, each edit has a contribution estimate with a confidence interval, and edits indistinguishable from zero are queued for removal.

- **Wild: run a random-nudge control tuner beside the real one** — FEATURE — value 4 — effort M — risk low — category: placebo
  Why: nothing shows the tuner beats chance. A control that nudges knobs randomly within their ranges is a baseline. Assumption: scoring on the exam is cheap enough to run twice.
  Done when: each cycle scores the real tuner's edit and a random edit on the same replay. A report shows the real tuner's win rate over random across cycles, and the tuner pauses if that rate is not above 50%.

- **Wild: settle a market of rival tuners by what the user reopens** — FEATURE — value 3 — effort L — risk med — category: selection
  Why: tuners with different objectives (cheapest, highest recall, fewest reopens) propose edits, and the user's real reopen rate, the signal Sampo does not author, settles the bets. Assumption: reopen events are logged per task.
  Done when: three tuner personas each get a stake, and after K tasks the persona with the lowest reopen rate gets more edit slots. A replay shows a deliberately bad persona losing its slots.

- **Wild: make every edit predict its own effect and check the prediction** — FEATURE — value 3 — effort M — risk low — category: self-knowledge
  Why: an edit that cannot say what it will change is not understood. Assumption: a child can name expected exam-kind deltas before scoring.
  Done when: each edit ships with a pre-registered prediction of which exam kinds move and in which direction. A scorecard line shows the share of predictions that came true, and edits from a tuner below 50% need a second reviewer.

- **Wild: pay back edit cost within a fixed number of tasks, or revert** — FEATURE — value 3 — effort S — risk med — category: ROI
  Why: edits that add depth carry token cost, and nothing forces them to repay it. Assumption: tokens per verified result is already measured.
  Done when: each edit that raises standing cost has a payback window of K tasks. If the measured saving or recall gain has not covered the cost by then, the edit auto-reverts and is logged with the reason.

Next question: Which depth-policy edits did the user override, reopen or hand-correct in the last month, and does the tuner see those corrections as labels or only the exam?
Next question: If the tuner and the exam both degrade silently, which signal not authored by Sampo would show it first?
