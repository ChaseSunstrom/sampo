# Brainstorm — lens: learning from Sampo's own ledger

- **Separate harness faults from model faults in every ledger outcome** — FIX — value 5 — effort M — risk low — category: label hygiene
  Why: trunk was red for about 40 classes for days, lanes go dormant (T-8882), and 381 reports never returned. Today all of these read as builder failures. Any verifier, router or LoRA trained on that data learns to blame models for Sampo's own bugs.
  Done when: each non-accepted lane carries `fault: harness|model|spec|env`, and a sample of 50 hand-labelled lanes agrees with it at least 85% of the time.

- **Charge late review findings to the reviewer** — FEATURE — value 5 — effort M — risk med — category: review learning
  Why: changes rounds have a p90 of 9. Some round-N findings point at lines that were already in the round-1 diff, which is goalpost drift rather than builder error. The ledger can tell drift from real regressions by diffing the hunk ages.
  Done when: `sampo ledger review-drift` reports the share of findings on unchanged hunks per lens. A reviewer prompt that front-loads those lenses lowers median rounds on a replayed month.

- **Fit turn and time budgets per task shape from the ledger** — PERFORMANCE — value 4 — effort S — risk low — category: budgets
  Why: builders hit turn limits and timeouts without a record (T-8695). A single global budget is too short for some shapes, which wastes the whole session, and too long for others, which burns tokens.
  Done when: budgets come from the p90 of successful lanes per shape. Unreturned reports drop on the next 100 lanes and token spend does not rise.

- **Compile the ledger into one columnar store at land time** — PERFORMANCE — value 4 — effort M — risk low — category: data
  Why: `.sampo/tasks` holds 2418 files and research 2836. The watchdog, learners and the throughput alarm all rescan them. One indexed table makes every learning query cheap and keeps it off the hook path.
  Done when: the watchdog throughput query runs in under 200 ms from the store, and a test proves the store and the source files agree.

- **Version the ledger schema with a written contract and migration tests** — CLEAN — value 4 — effort S — risk low — category: docs
  Why: new fields such as exit cause and fault get bolted on per task. Learners silently read old lanes with missing fields as "no_report". Undocumented fields can't be trained on safely.
  Done when: `docs/ledger-schema.md` is generated from the schema, `fm doctor` fails on an undocumented field, and old records migrate in a test.

- **Gate every learner on label coverage** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: right now 205 tasks have no exit cause, so a verifier trained today inherits that hole. A learner should refuse to train when too few labels are complete, and say why.
  Done when: `sampo learn` prints coverage per field and refuses below a set threshold (for example 90% exit cause), naming the gap.

- **Hash-chain ledger entries and sign them by lane** — SECURITY — value 4 — effort M — risk low — category: poisoning
  Why: lane output (diffs, reports, tool results) becomes training data, and an injected repo file could write fake "accepted" outcomes or crafted findings. That poisons the house critic and every LoRA trained from it.
  Done when: tampering with any past entry breaks `sampo ledger verify`, and learners skip unsigned entries.

- **Learn the dormancy hazard per phase and alarm on outliers** — FIX — value 4 — effort S — risk low — category: throughput
  Why: the review-to-accept p90 is 65 h, and dormant lanes are never re-reviewed (T-8882). A survival curve per phase, fitted on the ledger, names a stalled lane hours earlier than a fixed timer and names the phase that stalled.
  Done when: the watchdog lists lanes past their phase's p95 with the phase name, and on last month's replay it catches every T-8882-style lane.

- **Add `sampo why T-NNNN`: one lane's story from the ledger** — FEATURE — value 4 — effort S — risk low — category: developer experience
  Why: the user keeps asking diagnosis questions (why nothing was pushed in a week, why builders stopped). Each answer costs a research task. A single command can show the timeline, cost, rounds, fault class and cause.
  Done when: `sampo why` on T-8695 prints phase times, exit cause and the cost per round without any model call.

- **Answer ledger questions in plain words with the 27B writing SQL** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: the "questions earlier brainstorms left" are all ledger queries, for example "how many train reds pass on a fresh rebase". A local text-to-SQL step over the columnar store answers them for free, and the SQL is shown so it can be checked.
  Done when: 8 of the 8 left questions return a number together with the SQL that produced it.

- **Estimate each mechanism's effect from natural experiments in the ledger** — FEATURE — value 5 — effort M — risk med — category: causal (wild)
  Why: routing and prompt changes ship on known dates, so a regression-discontinuity or diff-in-diff around each ship date measures the effect on first-pass rate with zero new model runs. The cost constraint forbids Claude benchmark runs without a yes; this method needs none.
  Done when: a report gives an effect estimate with an interval for 5 past changes, and at least one of them matches a later controlled shadow run.

- **Simulate the scheduler from ledger arrivals before changing it** — PERFORMANCE — value 4 — effort M — risk low — category: simulation (wild)
  Why: finish-before-start (T-8883) and the fix-round cap (T-8884) change the queue's dynamics. A discrete-event simulator replaying real arrival and service times predicts the effect on the 65 h review p90 before deploying.
  Done when: the simulator reproduces last week's measured phase medians within 15%, then ranks three proposed policies.

- **Let the ledger write Sampo's own failure museum** — FEATURE — value 3 — effort S — risk low — category: docs (wild)
  Why: no idea is killed for ambition, and a failed spike gets more approaches. A generated page of the top 10 recurring failure shapes, each with its worst lane, the fix that worked and its cost, teaches both humans and briefs.
  Done when: the page regenerates nightly from the store, and every entry links to a lane and a still-passing regression test.

- **Push a one-line daily ledger pulse to the phone** — FEATURE — value 3 — effort S — risk low — category: devices (wild)
  Why: a week passed unnoticed with no pushes to GitHub because the full-suite gate refused every ship. Each morning the phone would get one line: landed, first-pass %, cost per landed task, and the one anomaly. A red trunk older than 12 h is shouted.
  Done when: a red trunk older than 12 h produces a notification within an hour of crossing the line, in a replay of 2026-11-26.

Next question: What share of non-accepted lanes since 2026-11-01 were caused by Sampo's own harness (red trunk, dormant lanes, lost reports) rather than the model? Every learned artifact's label quality depends on that number.
Next question: Which mechanism changes shipped on a known date with enough lanes before and after to measure their effect without new runs?
