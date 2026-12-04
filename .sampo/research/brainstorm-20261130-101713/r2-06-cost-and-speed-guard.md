# Brainstorm — lens: cost and speed guard

- **Give every intelligence feature a payback meter that switches it off when it loses money** — FEATURE — value 5 — effort M — risk low — category: cost guard
  Why: the pack's rule is that "tokens spent on verification must be paid back by fewer fix rounds". No idea so far checks this after launch. Each verifier, selector or pre-check logs its tokens and seconds against fix rounds avoided over a rolling 50 landed tasks. A feature whose balance goes negative turns itself off and files a task.
  Done when: `sampo cost features` lists each feature's net dollars and hours. A feature seeded with negative payback in a fixture is auto-disabled with a filed reason.

- **Keep a permanent feature-off holdout arm** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: "small-model mode" scored 9/129 against 8/129, which is too small a sample to trust. Lift from stacked features can't be separated without a control. Every 10th eligible task runs with all intelligence features off. Lift is then measured on live traffic, not only on the 88 exam scenarios.
  Done when: the ledger tags holdout tasks, and the weekly report shows first-pass rate and cost per landed task for both arms with a confidence interval.

- **Protect prompt-cache hit rate when briefs get richer** — PERFORMANCE — value 5 — effort S — risk low — category: cost guard
  Why: many queued ideas inject content into the brief (exemplars, past findings, lessons, negative memory). Placed early in the prompt, retrieved text busts the cached prefix and silently multiplies input cost. Fix the order as stable system prompt, then cards, then volatile retrievals last. Record cache-read share per session.
  Done when: fm doctor alarms if the median cache-read ratio for builder sessions drops more than 10 points week over week. A test asserts that retrieved blocks come after the stable prefix.

- **Stop best-of-N early when candidates agree** — PERFORMANCE — value 4 — effort S — risk low — category: local compute
  Why: S* used 16 samples. Most of that budget is wasted on easy tasks. Assumption: easy tasks converge fast. Sample in batches of 2 and stop once two candidates pass the same distinguishing tests with matching behaviour. Raise N only on disagreement.
  Done when: on replayed shadow-lane tasks, the mean samples per task falls by at least 40% with a Best@N within 1 point of fixed N=16.

- **Re-review only the delta after round one** — PERFORMANCE — value 5 — effort M — risk med — category: review cost
  Why: changes rounds have a p90 of 9 and fix rounds a p90 of 14, and each one is a full review. Round 2 and later should review only the changed hunks plus the open findings, with a full pass only at the final accept.
  Done when: review tokens per round 2+ drop by at least 60% on the ledger, and the escaped-bug rate (reverts within 7 days) does not rise over 4 weeks.

- **Route non-urgent Claude calls through the batch API** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: work like cold second reads, nightly lesson mining, exam smoke runs and deferred-queue triage sits for hours anyway, so it can take the roughly 50% batch discount. Assumption: the harness allows batch submission in headless `sampo run`.
  Done when: the ledger tags batch calls, and nightly job spend falls by about half with the same outputs on a replay.

- **Run only the tests a candidate touches in verifier loops** — PERFORMANCE — value 4 — effort M — risk med — category: speed
  Why: the constraint is "no full test suite per train", yet distinguishing tests and best-of-N need many runs. Use a test-impact map from coverage or imports to make each candidate check cost seconds, not minutes. The full suite stays at the existing gate.
  Done when: candidate verification time p50 is under 30 s on this repo. A replay shows no candidate passed impact-selected tests and then failed the full suite more than 2% of the time.

- **Cap output tokens per call type from observed useful length** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: Haiku and local outputs are verbose, and on the 27B every extra token is slow. Set `max_tokens` per call kind (verdict, tool call, diagnosis) at the p95 of past accepted outputs plus a margin. Retry truncation once, with a raised cap.
  Done when: output tokens per call kind drop by at least 25%, and the truncation-retry rate stays under 2%.

- **Add stage latency SLOs to the gate, not only hook benches** — FIX — value 4 — effort S — risk low — category: speed guard
  Why: `bench_hooks.py` guards hooks only. New brief-time retrieval, pre-checks and select stages can each add seconds unseen. Extend the bench to brief assembly, the pre-review screen and select, with p90 budgets checked in CI.
  Done when: a fixture that adds a 3 s sleep to brief assembly turns the gate red with the stage named.

- **Charge LAN-box time as a scarce resource with preemption** — FEATURE — value 3 — effort M — risk low — category: local compute
  Why: a cold first call takes 168–235 s, and shadow lanes, night shift, LoRA training and pre-review would all compete for one GPU. Add a priority queue (repair drafts first, then pre-review, then shadow, then training). Log GPU-seconds per task so "free" local work shows its real queue cost.
  Done when: the `sampo cost` ledger shows LAN GPU-seconds per landed task. A high-priority job preempts training within 10 s in a test.

- **Bisect cost regressions across Sampo's own commits** — FEATURE — value 3 — effort M — risk low — category: cost guard
  Why: about 40 classes went red on trunk unnoticed for days, so cost drift could go unnoticed the same way. When weekly cost per landed task rises by more than 10%, replay a fixed 10-scenario local/Haiku set at the commits in between. Name the commit.
  Done when: a planted prompt bloat commit is named by the bisect within 6 replays.

- **Wild: let tasks bid for model tiers from a weekly budget** — FEATURE — value 3 — effort L — risk med — category: routing
  Why: wild. Today routing is fixed (Haiku, then Sonnet after a red). Instead, each task bids from a weekly dollar pool with value = predicted fix rounds avoided × priority. The router clears the market, so spend goes where the ledger says it pays back.
  Done when: in an offline replay, the market allocation has a lower cost per landed task than the fixed ladder.

- **Wild: print a receipt for every landed task** — FEATURE — value 4 — effort S — risk low — category: delight
  Why: wild. The user cares about cost against frontier models. Each landed task gets a web UI receipt: dollars, LAN GPU-seconds, wall time by phase, fix rounds, and an estimated bare-frontier cost from the cost-matched exam ratio. It should be shareable.
  Done when: the task page renders the receipt with all five fields, and the totals reconcile with the ledger to the cent.

- **Wild: schedule local work by idle GPU and cheap power** — FEATURE — value 2 — effort S — risk low — category: local compute
  Why: wild. Assumption: the LAN box has idle windows and time-of-day power pricing. Night-shift, LoRA and tournament jobs fill measured idle windows, so the local intelligence layer never slows the user's own use of the box.
  Done when: a week of logs shows no user-facing LAN call waited on a background job longer than 5 s.

Next question: What is the current prompt-cache read ratio per builder session, and which brief fields change between turns?
Next question: How many fix rounds would one more verifier have to prevent to pay for itself at today's per-round token cost? In other words, what is the break-even number every proposal must beat?
