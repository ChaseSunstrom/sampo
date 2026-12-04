# Brainstorm — lens: bold bets

Most of the earlier questions need ledger queries; this lens can't answer them. One answer through the bold-bets lens: **the 65 h review-to-accept p90 matters more than any model gain.** Each idea below either removes a review or fix round, or turns idle wait time into selection.

- **Land low-risk classes optimistically behind an automatic revert fence** — FEATURE — value 5 — effort M — risk high — category: throughput
  Why: the review p90 is 65 h, while landed lanes take a median of only 1.2 h from builder done to trunk. For task classes whose ledger shows near-zero changes asked, land on green tests. Then run the review after landing and auto-revert on a FAIL. This moves wall time, not intelligence.
  Done when: for a chosen class, median done-to-trunk drops below 2 h and post-land reverts stay under a set rate over 30 days.

- **Keep trunk green with an overnight local bisect-and-quarantine** — FIX — value 5 — effort M — risk med — category: reliability
  Why: every ship since 2026-11-26 was refused, with about 40 classes red. No verifier helps while the gate is red. The 27B bisects each red class to its commit, drafts a revert or fix, and quarantines tests that are proven flaky.
  Done when: a newly red class is bisected and has a draft fix by the next morning, with no human action.

- **Collapse every intelligence mechanism into one generate → verify → select primitive with one budget knob** — CLEAN — value 4 — effort L — risk med — category: simplicity
  Why: the ideas list holds more than 200 overlapping mechanisms (verifiers, cascades, best-of-N, tournaments). Make one `sampo select` with pluggable generators and verifiers, plus a single `--budget` in dollars per landed task. Each mechanism becomes a plugin that is scored by payback.
  Done when: three existing mechanisms run as plugins of the primitive, and turning the knob changes spend without code edits.

- **Fill typed holes instead of writing free code** — FEATURE — value 4 — effort M — risk med — category: decomposition
  Why: the 27B's act-turn parse rate is 89.1%, and its context grows from 3k to 40k tokens. The planner, a frontier or Haiku model, writes a compiling skeleton with typed `todo` holes. The 27B fills one hole at a time with compiler feedback, using a fixed small context and no tool JSON.
  Done when: on 20 exam scenarios with typed languages, the 27B's hole-fill pass rate beats its 4/88 baseline.

- **Stream review over committed sub-steps while the builder is still working** — PERFORMANCE — value 4 — effort M — risk med — category: latency
  Why: fix rounds have a p90 of 14, and each one is a full builder session plus a review. The reviewer reads each sub-step commit as it lands, so findings arrive mid-build when they cost one turn instead of one session.
  Done when: the median number of fix rounds on lanes with streamed review falls against a feature-off holdout, with tokens per landed task flat or lower.

- **Sandbox every local-model lane in a no-network microVM with capability tokens** — SECURITY — value 4 — effort M — risk low — category: security
  Why: assumption: a 27B model is easier to steer through prompt injection than frontier models, and the shadow lanes run unattended overnight. Give each lane write access to its worktree only, no network and no secrets, with grants given as scoped tokens.
  Done when: a planted injection in a repo file cannot reach the network or files outside the lane in an exam scenario.

- **Attach a signed provenance record to every landed diff** — SECURITY — value 3 — effort S — risk low — category: supply chain
  Why: deferred T-0791 holds 18 supply-chain ideas, and local LoRAs and verifiers now pick what lands. The record says which model, which LoRA hash and which verifiers chose the diff, as a signed attestation in git notes.
  Done when: `git notes show` on any landed commit lists a verifiable model, LoRA and verifier chain.

- **Gate releases on executing the docs** — FIX — value 3 — effort S — risk low — category: docs
  Why: trunk went red because MASTER.md names `sampo run --service`, which isn't on trunk. The 27B extracts every documented command and example overnight and runs it in a sandbox. A documented claim that fails files a task.
  Done when: a doc naming a missing verb fails the nightly docs exam within 24 h.

- **Approve the night shift from a phone** — FEATURE — value 3 — effort M — risk low — category: devices
  Why: the only surface is the web UI, yet the user marks build or skip on checklists and wants work done "without prompting, waiting or checking". A responsive card shows the selected candidate's diff, its tests and verifier agreement, with one tap to accept or send back.
  Done when: a night-shift candidate is accepted from a phone browser and lands through the train.

- **One-command local setup: `sampo local up`** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: jarvis needs a warm model, grammar, LoRA and an authenticated endpoint, spread over many ideas. One verb probes the LAN, pins and authenticates the endpoint, warms the prefix and runs a 5-scenario smoke test.
  Done when: on a fresh machine, `sampo local up` reports a green local arm in under 10 minutes.

- **Pool every idle GPU on the LAN into a work-stealing swarm** — FEATURE — value 4 — effort L — risk med — category: performance (wild)
  Why: cold first calls take 168 to 235 s, and local inference is never allowed at 100% on this machine. Gaming PCs, Macs and laptops join as workers that pull micro-calls (hole fills, verifier votes) by hardware class.
  Done when: best-of-8 throughput doubles when one extra LAN device joins.

- **Ensemble different model families, not samples of one** — FEATURE — value 4 — effort M — risk med — category: selection (wild)
  Why: CodeMonkeys loses 12 points at selection, and the hybrid-verifier gains in R2E-Gym come from verifier diversity. Errors that don't correlate between families (a 27B, a coder 14B, a 7B) widen coverage more than a higher temperature does. Assumption: their errors really are uncorrelated.
  Done when: oracle coverage across three families beats 16 samples of the 27B at equal GPU-seconds.

- **Let Sampo bet against itself on the public scoreboard** — FEATURE — value 3 — effort M — risk med — category: bold bet (wild)
  Why: there is almost no cost-matched comparison in the literature. Before each landed task, the selector writes a sealed prediction (pass first time, fix rounds, cost). The predictions are revealed after the survival window and published as a calibration curve. Overconfidence becomes a visible bug.
  Done when: the web UI shows a weekly Brier score for Sampo's own predictions.

- **Retire the reviewer for any class where tests alone predict outcomes** — CLEAN — value 4 — effort S — risk high — category: simplicity (wild)
  Why: each fix round costs a full review. Where the ledger shows review findings add no predictive power over test results for a class, drop the five-lens review for that class completely, with the holdout arm watching.
  Done when: review tokens per landed task fall in the retired classes while revert rates stay within the holdout's interval.

Next question: How many of the ~40 red classes on trunk are flaky versus real regressions, and how long would trunk stay green if bisect-and-quarantine ran nightly?

Next question: Which LAN devices besides jarvis exist, with which GPUs and which hours idle, so a swarm's capacity can be sized before it's built?
