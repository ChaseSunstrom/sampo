# Brainstorm — lens: landing latency: builder done to on trunk in under 2 hours for every lane

- **Stamp every lane with a stage clock from done to trunk** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: we know only the total (median 42.6 h, p90 179 h). The pack cannot say whether the hours go to review wait, fix rounds, close refusals or train wait, so every landing idea above is a guess. Record done, review start and end, each fix round, close pass, train enter and trunk.
  Done when: every landed lane has stage timestamps that sum to its done-to-trunk time within 1%, and `fm doctor --landing` prints the median per stage.

- **Give each stage a time budget, and move a lane to its fallback path when it breaches** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: p90 is 179 h, so lanes sit with nothing acting on them. Example budgets: review starts within 15 min, fixes finish in 45 min, the close passes in 10 min. A breach triggers a defined move (escalate the model, split the lane, or land the green prefix), not a page.
  Done when: in a replayed day, no lane stays in one stage past its budget without a recorded fallback event.

- **Land the green prefix of a lane's commits and file the rest** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: 723 of 955 fix rounds were followed by another changes_asked, and 63 lanes a day return without landing. Commits that already pass and draw no open finding wait on the one commit that doesn't.
  Done when: a test lane with 3 clean commits and 1 commit with an open finding lands the 3 on trunk and files a task holding the 4th.

- **Quarantine refusal hot spots after the third refusal of the same gate** — FIX — value 4 — effort S — risk low — category: reliability
  Why: 64 tasks hold 72% of 4,730 gate refusals. They loop through the gate, burn lead turns and hold train slots. After the third identical refusal, pull the lane out of the land loop and hand it to one fixer with the refusal text and a scratch test run.
  Done when: no task records more than 3 consecutive identical refusals, and the refusal total drops by ≥50% on a replayed week.

- **Keep waiting lanes rebased continuously so conflicts surface while context is warm** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Why: with a 42.6 h median wait, lanes drift far from trunk, and some of the 95 lane_train_red likely come from stale bases. Assumption: drift is a real share of reds; the stage clock will confirm it. Rebase every ready lane after each trunk move and rerun only the gates whose inputs changed.
  Done when: no ready lane is more than 1 trunk commit behind, and lane_train_red caused by conflict or drift is counted separately and falls.

- **Drain the 315-item ship backlog with one amnesty pass** — CLEAN — value 4 — effort S — risk med — category: user value
  Why: 315 items wait at ship. New policies only help new lanes. One scripted pass rebases each item, runs its gates, lands the green ones in batched trains, and returns the rest with a single reason each.
  Done when: the ship queue is under 30 items, and each returned item carries one reason id.

- **Age lanes in the ready queue so the oldest jumps ahead** — FIX — value 4 — effort S — risk low — category: performance
  Why: the p90 of 179 h against a 42.6 h median is a starvation tail. Ranking by unblock value alone lets low-value lanes wait for days. Add priority as a lane ages, with a hard jump-the-queue rule at 24 h.
  Done when: in a queue simulation over the 8-day ledger, p90 done-to-trunk is ≤ 3× the median.

- **Route each returned-not-landed lane by its return reason, with a deadline** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: 63 lanes a day come back from land with nothing assigned to act on them. Map each reason (red test, conflict, close field, finding) to one owner role and one next command, and close the lane within 2 h or split it.
  Done when: every return event carries a reason, an owner role and a due time, and no returned lane is older than 2 h without a new event.

- **Scale reviewer concurrency with ship-queue depth** — PERFORMANCE — value 3 — effort S — risk low — category: performance
  Why: assumption: review waits in a fixed-width queue while 315 items wait downstream. Add Haiku reviewers when the queue deepens, inside the existing cost envelope, and admit lanes oldest first.
  Done when: the review-start wait median is under 15 min on a day with more than 50 lanes done.

- **Show each lane's landing ETA at done, and explain every miss in the morning receipt** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the user is asleep. The morning view should answer "what landed and why not" in one line per lane. The ETA comes from the stage-clock medians.
  Done when: every lane marked done shows an ETA, and every lane that missed it shows the stage that overran.

- **Wild: Give the ship queue its own merge-captain agent and take landing away from the lead** — FEATURE — value 5 — effort M — risk med — category: agents
  Why: the lead is 71% of spend, and 19,273 of its turns start from tool results, many of them land chores. A Haiku captain owns only drain: rebase, train, retry, split. It reports landed or returned events only. (wild)
  Done when: the lead takes zero turns on land or train events in a replayed day, and landed per day does not fall.

- **Wild: Land low-blast-radius lanes first and review them after, with automatic revert on a finding** — FEATURE — value 4 — effort M — risk high — category: performance
  Why: docs and CHANGELOG lanes (2,964 findings in that class) and test-only lanes wait the full review cycle for changes that cannot break runtime. Land them on green gates, review within the hour, and auto-revert on any blocking finding. (wild)
  Done when: docs-only lanes reach trunk in ≤ 30 min, and a planted bad docs lane is reverted automatically.

- **Wild: Rebuild a lane from its brief on today's trunk once it is 24 h old, and race the rebuild against the rescue** — FEATURE — value 3 — effort M — risk med — category: reliability
  Why: the long tail (179 h) is lanes being nursed through round after round. A cheap Haiku rebuild on a fresh base often beats rescuing a stale lane. Whichever is green first lands, and the other is discarded. (wild)
  Done when: no lane passes 48 h without a rebuild attempt, and the rebuild's win rate is recorded per lane class.

Next question: Of the 42.6 h median, how many hours pass before review even starts, and is that wait set by reviewer concurrency, lead attention or lane-start limits?
Next question: Of the 95 lane_train_red, how many pass on a fresh rebase alone? That decides whether continuous rebasing or bisection gives more of the 2 h target.
