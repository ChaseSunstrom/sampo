# Brainstorm — lens: inversion: false and runaway triggers

- **Patch-id event keys for git triggers** — FIX — value 4 — effort S — risk low — category: dedupe
  Why: tier 3. Rebase, force-push and amend change SHAs, so a SHA-keyed watcher re-fires on identical content. The pack covers exactly-once keys but not content identity. Assumption: the watchers key on SHA today.
  Done when: a scenario that rebases a branch with no content change starts 0 new tasks, and a one-line edit after the rebase starts exactly 1.

- **Earn-to-fire token bucket per trigger** — FEATURE — value 5 — effort M — risk med — category: trigger economy
  Why: tier 4. Static caps and breakers exist, but nothing ties fire rights to usefulness. Each trigger earns credit when its result survives (merged, not reverted within N days) and loses it when reverted. A trigger at zero credit goes to shadow mode and needs one yes to return.
  Done when: in a replayed 30-day ledger, a trigger whose last 3 outputs were reverted drops to shadow without any human action, and a trigger with kept results keeps its rate.

- **Writer-attribution filter for file triggers** — SECURITY — value 4 — effort M — risk med — category: provenance
  Why: tier 3. A dependency postinstall, a build step or a sync tool can touch watched paths and look like user activity. Assumption: today's `--on-change` is a sha1 of content and has no writer information. Use fanotify or inotify plus a build-dir exclusion derived from `.gitignore`.
  Done when: a scenario where `npm install` rewrites a watched config starts nothing, and the same edit made by the user's editor starts a task.

- **Oscillation detector across trigger-born commits** — FIX — value 4 — effort M — risk low — category: runaway
  Why: tier 3. Two triggers can undo each other (a formatter and a linter, or a fixer and a reverter). Loop guards by lineage depth miss this because each fire is a different lineage. Detect when a trigger-born hunk inverts an earlier trigger-born hunk, then freeze both triggers and file one question.
  Done when: a planted two-trigger ping-pong stops after at most 2 cycles and produces a single inbox item that names both triggers.

- **Two-observation rule for CI and issue triggers** — FEATURE — value 4 — effort S — risk low — category: false triggers
  Why: tier 3. The pack has a flaky-test scenario and debounce, but no rule that a red result must be confirmed. Require a second observation after a delay, from a rerun or a different signal, before a fix task starts. A red that turns green on rerun is logged as a flake and costs 0 tokens.
  Done when: a cassette where CI is red once then green starts no task, and a cassette where it stays red across both observations starts one.

- **Litter budget for trigger-born artifacts** — FIX — value 3 — effort S — risk low — category: resource runaway
  Why: tier 2, with a tier-3 stretch of auto-reaping. Runaway is not only tokens. Worktrees, branches, logs and run-cache entries pile up unattended. Cap their count, disk use and age, with a visible reaper that deletes only what the trigger itself created.
  Done when: a 500-fire storm on a fake clock leaves at most the configured number of worktrees and bytes, and the reaper never touches a user-created branch.

- **Unread-output backpressure** — FEATURE — value 5 — effort M — risk low — category: user trust
  Why: tier 4, from the open question about the cost of false alarms. If morning cards go unread or unopened for N days, trigger-born starts throttle toward zero and the next card says why. This reads the user's silence as a rate signal and does not interpret it as consent.
  Done when: simulated ignoring of 5 cards halves the allowed fires per day, and one opened card restores the rate.

- **Blame-layer verdict on every reverted trigger result** — FEATURE — value 4 — effort M — risk med — category: learning
  Why: tier 4. A misfire can be the event, the router rule, the task type or the executor. Classify each revert into one of those layers and route the lesson there, so a router bug isn't "fixed" by weakening the executor. This differs from minting a scenario, which doesn't say which layer to change.
  Done when: 10 planted misfires, 2 per layer, are attributed to the right layer at least 8 times, and each produces a scenario in the matching exam family.

- **Declared fire-rate envelope per trigger** — FEATURE — value 4 — effort S — risk low — category: anomaly
  Why: tier 3. Every trigger declares an expected fires-per-week range at install, shown on the yes card. Observed rate outside the range auto-pauses it. This catches slow runaways that a storm breaker misses, such as 3 fires a day for a month.
  Done when: a trigger declared at 1–3/week that fires 9 times in a week is paused and reports its declared and observed numbers.

- **Dry-fire diff report before first enable** — FEATURE — value 4 — effort M — risk low — category: install queue
  Why: tier 3. Before the one yes, replay the trigger against the last 30 days of real events and list what it would have started, each marked would-keep or would-regret from the ledger. Assumption: the ledger holds enough history, which is a question the pack leaves open.
  Done when: the yes card shows a would-have-fired list with outcomes for a trigger proposed from history, and the list matches a hand count on a fixture.

- **Wild — Counterfactual-start label** — FEATURE — value 4 — effort M — risk low — category: precision metric
  Why: wild, tier 4. In the morning card, ask one question per self-started task: "would you have started this within a day?" Measure precision as the share of yeses. This gives the trigger exam a number for user value that isn't a proxy.
  Done when: the label is stored per task and `exam.jsonl` reports precision-by-trigger over the last 14 days.

- **Wild — Decoy project honeypot** — SECURITY — value 3 — effort M — risk low — category: false positives
  Why: wild, tier 3. Keep a live scratch repo that receives realistic noise (bot comments, lockfile churn, hostile issue text) and must never start a task. Any fire there pages immediately, so false positives show up in production-like conditions before real repos see them.
  Done when: a nightly noise batch yields 0 starts, and a deliberately loosened rule makes the honeypot fire and raise an alert.

- **Wild — Trigger autopsy as a replayable story** — DELIGHT-style FEATURE — value 3 — effort M — risk low — category: explainability
  Why: wild, tier 3. When any trigger is paused, show a 20-second replay of the event, the routing decision, the task started and the revert, so "why did this start?" is answered visually and not read from logs.
  Done when: `fm trigger replay <id>` renders event→route→task→outcome for a planted misfire and exits 0 offline.

- **Wild — Inverse-exam: score the quiet** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: wild, tier 4. Add a held-out family where the planted event is a decoy that looks urgent, such as a hostile "URGENT fix now" issue or a red badge on a docs-only change. Perfect score is starting nothing. Weight false-start cost above missed-start cost, as the user's reaction to false alarms implies.
  Done when: the family runs on the fake clock, and the baseline "fire on everything" router scores below the do-nothing router.

Next question: Which trigger-born result types are fully reversible with one command, and which ones are only reversible by convention?
Next question: What do the user's actual revert, close and ignore events say about which trigger kinds they have already silently rejected?
