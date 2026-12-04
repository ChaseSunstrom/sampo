# Brainstorm — lens: deepen: exam

- **Build a depth-tuner exam loop (combine fake-alternative, trap, and recall curves)** — FEATURE — value 5 — effort L — risk med — category: exam
  Why: the category's ideas (fake-alternative family, S-task traps, recall-versus-tokens curve) each yield one number; the depth governor needs them together to set per-tier depth. Assumption: the tuner is not yet built.
  Done when: `sampo exam depth` prints, per tier S/M/L, the depth (readings, approaches) maximizing verified-result-per-token on train scenarios, and a held-out run confirms it beats the current fixed depth.

- **Add a paired "same scenario, three depths" arm** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the capability is scored on readings/approaches versus answer key, but that never shows whether more depth helped. Running each scenario at shallow/default/exhaustive gives marginal value directly.
  Done when: the scorecard shows for each of the 27 scenarios the answer-key coverage and tokens at three depths, and flags scenarios where deeper lost.

- **Back-test the procedure on closed FIX tasks** — FEATURE — value 5 — effort L — risk med — category: exam
  Why: .sampo/tasks holds 2418 tasks with known outcomes, including the dropped ones whose premise was refuted (T-1101, T-3436 class). Real answer keys that Sampo didn't author.
  Done when: for 20 closed FIX tasks, the thinking step run on the original request alone is scored on whether it lists the reading and approach that the task's final fix or drop reason used, reported per tier.

- **Mine "premise refuted" drops into a readings exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the pack's dropped list (premise refuted, premise outdated, measured not built, task closed) is a ready answer key: the right answer was "check the premise first". Assumption: drop reasons are stored in task files.
  Done when: a new exam kind `premise` has at least 9 scenarios derived from real drops, 3 held out, and the scorecard lists whether the plan's first step probes the premise.

- **Ground the kill-reason grader with executable probes** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: grading kill reasons by text lets fluent filler pass. Each rejected approach must name a probe that the exam runs in a sandbox, and the kill counts only if the probe's result matches the claim.
  Done when: a scenario with a planted wrong kill reason (probe result contradicts it) is scored as failed, and a correct one passes, with zero model calls in the check.

- **Plant a correct loser and an order-swapped twin** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: combines the "winner was the loser" and order-invariance ideas: each scenario is built so the right answer is the least obvious option, and run twice with options listed in reverse. Rigged first instinct shows up as a score gap.
  Done when: the scorecard prints the choice-flip rate and the accuracy on correct-loser scenarios, and fails the capability if the flip rate exceeds a set bound.

- **Wild: Let the exam breed its own hardest scenarios** — FEATURE — value 4 — effort L — risk med — category: exam
  Why: wild. A tool-less child mutates scenarios that the current thinking solves (add a distractor, swap the constraint, make the cheap option wrong) and keeps the ones that make it fail, then holds them out. Fits the steer that exam scenarios come from a child that never sees Sampo's code.
  Done when: one round produces at least 5 new scenarios that the current procedure fails and the oracle arm passes, filed as train and held-out.

- **Wild: Run a tournament of thinking procedures** — FEATURE — value 4 — effort L — risk med — category: exam
  Why: wild. Self-modification variants of the procedure (shorter lists, ledger-first, probes-first) each play the whole exam; the table ranks them by verified result per token and the winner is proposed as a rule edit, provisional until the final exam.
  Done when: `sampo exam tournament` ranks at least 4 variants on the same held-out scenarios with a confidence interval, and writes the winner as a task, not a direct edit.

- **Wild: Replay the user's corrections as a counterfactual exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: wild. Each time the user steered ("pause every run", "never block on me"), ask what a thinking pass should have raised beforehand; score whether it would have named that reading. The pack's missed-asks list (T-3857 to T-3883) is itself 8 test cases.
  Done when: for the 8 missed asks, the exam reports how many the thinking step on the preceding context would have raised as a reading, with the quoted clause.

- **Add a cheap zero-model screen arm before any session arm** — PERFORMANCE — value 3 — effort S — risk low — category: exam
  Why: the standing rule defers session arms to the end of the run. A free arm (embedding or keyword match of listed readings against the key) gives a regression signal every generation. Assumption: embedding arm not yet built.
  Done when: the free arm runs on all 27 scenarios in under a minute with no tokens, and its rank order matches the Haiku arm's on at least 80 percent of pairs.

- **Score stopping, not just coverage** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: exhaustive thinking can fail by never stopping. Record the point at which each new reading stopped adding a failure mode, and grade whether the plan stopped within one step of the oracle's stopping point.
  Done when: the scorecard prints over-think and under-think counts per tier, and S-task scenarios fail when the plan exceeds the tier's token ceiling.

- **Publish the exam as a held-out leaderboard on the site** — FEATURE — value 2 — effort S — risk low — category: exam
  Why: the standing rule publishes Genesis data to the site; showing thinking depth versus result across generations makes regressions visible.
  Done when: site/genesis shows per-generation held-out score, tokens per verified result and flip rate for exam kind #2.

Next question: Which closed tasks carry a recorded "what I should have considered" that could serve as answer keys without being authored by Sampo?
Next question: When the tuner lowers depth for S tasks, which exam signal would catch the first real regression before the user does?
