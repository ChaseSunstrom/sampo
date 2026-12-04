# Brainstorm — lens: orchestration and decomposition

- **Schedule leaves by critical-path slack, not by task** — FEATURE — value 5 — effort M — risk med — category: scheduling
  Why: the pack forbids slow local calls on the critical path, yet the 27B is used only as a shadow. Computing the task DAG's critical path lets leaves with slack (docs, extra tests, side refactors) go to the 27B during idle hours, while Haiku or Sonnet keep only critical leaves. Plug-in: plan → dispatch. Kill test: replay 50 split tasks from the ledger. If the slack leaves would have finished after their parents needed them more than 10% of the time, drop the idea.
  Done when: `sampo plan --show-slack` marks each leaf as critical or slack, and the ledger shows slack leaves landed by the 27B with no added wall time on their parents.

- **Fork on context growth instead of growing the transcript** — FEATURE — value 5 — effort M — risk med — category: decomposition
  Why: lane context grows from 3k to 40k tokens and every turn gets slower. When a builder passes about 15k tokens, it emits a typed handoff of the remaining work as new leaves and stops. Each new leaf starts cold and small. This is not the same as "recurse when stuck": the trigger is size, not failure.
  Done when: on the exam, the p90 context per turn is at most 16k, and pass rate holds or rises against a no-fork arm at equal tokens.

- **Validate a batch's decomposition before any builder starts** — FIX — value 4 — effort S — risk low — category: batching
  Why: the dropped T-8860 batch had to be redone because its criteria's verify commands named `test_lanes`, which contained none of the target classes. A cheap static pass checks two things per batched item: every verify command resolves to existing tests (or to tests the item creates), and no two items share a criterion.
  Done when: replaying the T-8860 batch is refused at intake with the unresolved verify command named.

- **Model-check the lane state machine for states with no exit** — FIX — value 5 — effort M — risk low — category: orchestration
  Why: two earlier misses were orchestration holes. T-8882 found dormant lanes that are never re-reviewed, and 381 builder reports never returned. Encode the lane states and events as a small transition table, then exhaustively search for states with no owner or no next event. A property test runs it on every change to the state table.
  Done when: the checker reports the dormant-lane state on the pre-T-8882 commit and passes on trunk.

- **Co-schedule lanes by logical coupling to cut train reds** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Why: the write-set partition only applies inside one task, while 95 `lane_train_red` events come from lanes landing together. Using git co-change coupling, the dispatcher delays a lane whose files are strongly coupled to a lane already in flight. Assumption: a meaningful share of reds come from coupled concurrent lanes rather than flaky tests.
  Done when: over 7 days, the train-red rate per landed lane drops, with median queue delay up less than 10 minutes.

- **Give each DAG a budget envelope that leaves draw from and refund** — FEATURE — value 4 — effort M — risk low — category: budgets
  Why: the cost goal is one tenth of plain Claude Code per task, but budgets are set per call or per week. Splitting the parent's envelope across leaves turns an overrun into a decision point (split further, escalate, or stop), not silent spend. Unused budget returns to siblings.
  Done when: every split task in the ledger shows envelope, drawn and refunded, and none exceeds its envelope without a recorded decision.

- **Measure contract drift and re-plan when it fires** — FEATURE — value 4 — effort S — risk low — category: decomposition
  Why: the planner already emits an interface-and-test contract, but nothing tracks edits to that contract after leaves start. Edits mean the split was wrong and sibling leaves are now building on sand. When a contract hash changes mid-run, siblings pause and the lead re-plans.
  Done when: the ledger records contract edits per task, and tasks with drift show fewer fix rounds after the pause rule than before it.

- **Rewind to the last green sub-step and re-split, instead of fixing forward** — FEATURE — value 4 — effort M — risk med — category: fix rounds
  Why: fix rounds have a p90 of 14, and each is a full session. Sub-steps are already committed, so after fix round 2 the lead can reset to the last green commit and re-decompose only the remainder with the diagnosis attached. Kill test: compare against T-8884's escalate-after-round-2 on replays.
  Done when: on replayed long-fix tasks, rewind-and-re-split reaches accept in fewer total builder sessions than fixing forward.

- **Make integration its own leaf with its own oracle** — FEATURE — value 3 — effort S — risk low — category: decomposition
  Why: leaves pass alone and then fail together. Declaring an explicit integration leaf, whose acceptance test covers the parent's done-when criteria, makes the failure attributable. Run it on a different model family from the leaves, since cross-family checks catch shared blind spots.
  Done when: every split task has an integration leaf, and its failures name the leaf contract they break.

- **Merge identical review findings across lanes into one shared fix leaf** — FEATURE — value 4 — effort M — risk med — category: review — wild
  Why: assumption: the same finding class (env guard, path handling) recurs across concurrent lanes. Today each lane pays its own fix round for it. Cluster open findings by normalised shape, fix the cause once on trunk, and rebase the lanes onto it.
  Done when: the weekly count of fix sessions per distinct finding cluster falls below 1.5.

- **Let the 27B plan overnight while the frontier tier only executes** — FEATURE — value 4 — effort M — risk med — category: planning — wild
  Why: this is the inverse of architect and hands. Planning is offline, latency-tolerant and checkable by a coverage test, which suits the slow LAN box. The 27B drafts several splits per queued task overnight, a coverage-and-overlap checker filters them, and the morning lanes start from a verified plan with no planning turns.
  Done when: queued tasks carry a pre-verified plan, and lead planning tokens per task fall by at least 30% with first-pass rate unchanged.

- **Run long-lived file stewards on the 27B** — FEATURE — value 3 — effort L — risk high — category: agents — wild
  Why: a cold call takes 168 to 235 s, and hot files recur. One 27B steward per hot module keeps a warm KV prefix for that module and answers leaf questions about it ("where is X validated?", "will this break Y?") within seconds, off the critical path.
  Done when: steward answers on hot files average under 10 s, and leaves that queried a steward need fewer reads than leaves that didn't.

- **Let the orchestrator replay its own week under alternative policies** — FEATURE — value 4 — effort L — risk low — category: orchestration — wild
  Why: the throughput alarm names no cause, and the review p90 is 65 h. Re-simulate last week's ledger arrivals under several policy variants (finish-before-start, slack scheduling, coupling gates) and post the winning policy diff as a PR for the user to approve.
  Done when: the weekly report shows the counterfactual landed-hours for each policy, and the chosen policy's prediction holds within 20% the following week.

Next question: Of tasks that were split into leaves, how many fix rounds traced to the split itself (contract or overlap) rather than to leaf code, and does the ledger record a split's shape at all?
Next question: What share of lane time is waiting on another lane, a reviewer or the lead, as opposed to doing work? Decomposition only pays if the waits are not the bottleneck.
