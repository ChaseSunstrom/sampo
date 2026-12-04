# Brainstorm — lens: cost and speed guard

- **Charge escaped bugs back to the lane that shipped them** — FEATURE — value 5 — effort M — risk low — category: cost accounting
  Why: "cost per landed task" can be gamed by landing cheap, broken diffs. The ledger already records reverts and train reds. Without lifetime cost, every intelligence idea that trades verification for speed looks free.
  Done when: each landed task's cost row includes the tokens of every later fix, revert or train-red task that blame-traces to it, and the scoreboard ranks routing policies by that lifetime figure.

- **Evaluate routing and verifier policies offline before turning them on** — FEATURE — value 5 — effort M — risk med — category: cost guard
  Why: the ledger holds outcomes per route (Haiku first, Sonnet after red). Off-policy estimation (inverse propensity over logged choices) costs zero model calls. The "replay harness" idea spends calls; this one doesn't.
  Done when: `sampo cost simulate --policy X` prints predicted cost per landed task with a confidence interval, and a turned-on policy's real 2-week figure lands inside that interval.

- **Kill runaway lanes on burn rate, live** — FEATURE — value 4 — effort S — risk med — category: speed guard
  Why: 381 builder reports never returned (205 tasks), and context grows from 3k to 40k tokens, so late turns cost the most. Today's watchdog alarms after the fact. Assumption: some of those sessions looped on reads or edits.
  Done when: a lane whose tokens per committed line exceed 3× its task class's p90 is paused, its WIP saved through the resume() path, and a diagnosis filed. The watchdog page shows tokens saved by these pauses.

- **Lint the critical path structurally, not only by bench** — CLEAN — value 4 — effort S — risk low — category: performance
  Why: the constraint is "nothing new on a hook path or builder start; no slow local call on the critical path". bench_hooks catches it only when it's slow on that run.
  Done when: a test walks the import and call graph from every hook entry and from builder start, and fails if any LAN, local-model or network client is reachable.

- **Print a token delta on every prompt or card change** — FEATURE — value 4 — effort S — risk low — category: cost guard
  Why: richer briefs (exemplars, past findings, convention cards) are the most common idea above. Each one silently inflates every call.
  Done when: CI on any diff touching briefs, cards or skills prints the per-call-type token delta and its effect on prefix-cache stability. It refuses a delta over 10% unless the commit carries an expected-payback line.

- **Cache exact model responses by input hash** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: cold Haiku reads, Sonnet second reads and lens reviews re-run on unchanged files and unchanged charters (the tower rule reads every file). Identical input means the verdict can be reused.
  Done when: rerunning `fm genesis sweep` on an unchanged tree makes zero model calls and reports cache hits.

- **Keep shadow lanes out of real-lane slots** — FIX — value 4 — effort S — risk low — category: speed
  Why: local first calls take 168–235 s, and "finish before start" (T-8883) shows slots are scarce.
  Done when: shadow lanes run in a separate slot pool with a deadline. A test proves a real lane never waits on a shadow for a runner slot, worktree lock or LAN request.

- **Pre-register a kill criterion and budget for every intelligence experiment** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: "small-model mode" scored 9/129 vs 8/129 and needed a human to call it dead. There are 200+ ideas above, and the payback meter only acts after a feature ships.
  Done when: `sampo task` refuses an experiment task without a metric, a minimum effect, a spend cap and an end date. On the end date it auto-closes the task with the result.

- **Report the exam as a Pareto front of pass, dollars and minutes** — FEATURE — value 4 — effort M — risk low — category: cost guard
  Why: "no idea may raise cost per landed task" is a two-axis rule, but the exam reports pass counts only. This runs on Haiku and local arms only, with no Claude benchmark without the user's yes.
  Done when: the exam emits pass/$ and pass/minute. A change that moves the front inward on the held-out set blocks its ship with the dominated point named.

- **Count wasted spend by exit cause** — FEATURE — value 3 — effort S — risk low — category: cost accounting
  Why: T-8695 records why builders stop, but nothing prices it. The salvage question ("how many unreturned lanes had green work?") needs a dollar figure.
  Done when: the watchdog shows tokens spent in sessions that returned no report, split by turn limit, API error, kill and timeout, with a weekly trend.

- **Price every mission before it runs (wild)** — FEATURE — value 4 — effort M — risk low — category: cost guard
  Why: this very run (`--rounds 4 --deepen 3`, 10 lenses) has no forecast. Ledger history of past `fm ideas` and Genesis runs can predict spend and wall time.
  Done when: `fm ideas` and `fm genesis` print a projected cost and duration from past runs. They abort without asking if the projection exceeds the fm budget cap, and the actual figure is logged next to the forecast.

- **Show a meta-tax meter: Sampo improving Sampo vs shipping user work (wild)** — FEATURE — value 4 — effort S — risk low — category: cost visibility
  Why: 2836 research files, 2418 tasks and 1051 tower commits. A repo can spend most of its budget on self-improvement, and nothing shows the share.
  Done when: the web UI shows the weekly share of tokens on tower, brainstorm and self-filed tasks vs user-asked tasks. A steerable ceiling holds self-work when the share is crossed.

- **Auto-write a cost post-mortem for every 3×-envelope task (wild)** — FEATURE — value 3 — effort M — risk low — category: learning
  Why: fix rounds have p90 14 and changes rounds p90 9, but each expensive outlier is never explained.
  Done when: any landed task above 3× its class median gets a Haiku-written post-mortem naming the turn range that burned the spend. Recurring causes become a lesson card, and that card's recall rate is tracked.

Next question: What share of total weekly spend is lead/orchestrator turns vs builders vs reviewers vs self-improvement, and has any single one of those grown faster than landed tasks over the last month?
Next question: Which recorded cost figures come from provider billing and which from Sampo's own token estimates, and how far apart are they?
