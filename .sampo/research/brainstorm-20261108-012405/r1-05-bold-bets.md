# Brainstorm — lens: bold bets

- **Compile the goal into an executable finish line** — FEATURE — value 5 — effort L — risk med — category: done-detection
  Why: the aspect says the tower must know when it's "actually done rather than merely stopped", and nothing in the pack shows a machine-checkable definition of done. Assumption: a goal can be turned into 10-40 checks (commands, scenario runs, file or behaviour assertions) that a cold reader approves before work starts.
  Done when: `sampo goal compile "<vague goal>"` writes `finish.md` with at least 10 checks, each a runnable command or named exam scenario, and `sampo goal status` prints passed/total.

- **Teardown the best-in-class peers before decomposing** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: the aspect asks for "what a finished, best-in-class version contains". Assumption: today the decomposition comes from the goal text alone. A tool-less child names the 4-6 best comparable products and lists their capabilities, and the diff against the current repo seeds the plan.
  Done when: the plan carries a `peers` table, and every top-level milestone cites a peer capability or a user quote.

- **Journal every Kalevala step to a write-ahead log with idempotent replay** — FIX — value 5 — effort M — risk med — category: crash-safety
  Why: the aspect says the plan survives "days, across crashes and compactions", and T-3843's session steps are new and unattended. Assumption: a killed step today can leave half-filed tasks or double-filed ones.
  Done when: killing a session step at each of its 5 write points and rerunning leaves exactly one copy of each filed task, and the test is in the suite.

- **Re-plan only the subtree a world change touched** — FEATURE — value 4 — effort L — risk med — category: plan-maintenance
  Why: the steers show direction changing daily (SESSION_K 2→4, the rename, new skills asks), so a multi-day plan goes stale. Each plan node stores the hashes of the steers and files it assumed, and a change invalidates only the nodes that depend on it.
  Done when: editing one steer re-plans only the dependent nodes (`sampo goal replan --dry-run` lists them), and the others stay byte-identical.

- **Require a cold "what's still missing" stranger to come up empty twice before declaring done** — FEATURE — value 5 — effort M — risk low — category: done-detection
  Why: the user's recurring complaint is hand-work and re-asks after "done" (T-3857..3883, "audit the missed angle after every hand-work day"). Two tool-less children on different models get only the goal and the final artifacts, and each must name a missing capability. "Done" needs two consecutive empty answers.
  Done when: a planted missing capability in a fixture goal is named by the stranger, and a complete fixture passes two rounds.

- **Make every milestone a shippable slice** — FEATURE — value 4 — effort M — risk low — category: ordering
  Why: with a spend cap per round and a 4-session wave, a plan can stop anywhere. Order milestones so each leaves a working product, not a half-built layer. Assumption: the current decomposition is by component.
  Done when: the plan check fails any milestone with no user-visible check that passes alone.

- **Burn-down forecast with spend, sessions and a finish date** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: the pack shows a cap that "bounds spend between share checks" but no way for the user to see how far off done is. Fit it from closed-task rates per tier.
  Done when: `sampo goal status` prints "N of M checks, about X sessions, about $Y, finish around <date>", with an error band after a backtest on 3 past goals.

- **Fence the finish line against loosening by the tower** — SECURITY — value 4 — effort S — risk low — category: integrity
  Why: it answers the open question about files the tower can write. The tower writes the plan and `finish.md`, so it could lower its own bar. Checks may be added freely, but removing or weakening one needs a recorded user yes, enforced by a hash in a file the session steps can't write.
  Done when: a session step that edits a check down fails `sampo doctor` and the sweep, with a test.

- **Log wrong stops and score the stop rule against them** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: it answers the earlier question about the cost of a wrong stop. Record each reopen, reviewer catch or hand-fix after a "done" claim, link it to the claim, and report the rate per goal type.
  Done when: `sampo goal stops` lists claims with later contradictions, and the scorecard shows a wrong-stop rate.

- **Wild: Interview the user one month after finish** — FEATURE — value 4 — effort M — risk med — category: foresight
  Why: assumption: a child role-plays the user thirty days after "done", using the user's own corrections and complaints as its voice, and lists what it would be annoyed about. Those complaints become plan items before the tower stops.
  Done when: on 3 replayed past goals, the child names at least one complaint the user actually made later.

- **Wild: Race two decompositions at 10% scale** — FEATURE — value 3 — effort L — risk med — category: planning
  Why: assumption: two different decompositions (by user flow vs by component) each build the first slice on separate lanes. The one that closes more finish-line checks per dollar becomes the plan.
  Done when: the race report shows both candidates' checks passed and cost, and the loser is parked with a reason.

- **Wild: Hand the user a "finish by" date and back-chain it** — FEATURE — value 3 — effort M — risk med — category: scheduling
  Why: assumption: the user says "done by Friday" and the tower orders milestones to fit the budget and cap, cutting scope in the open by listing what would not make it, instead of silently stopping short.
  Done when: given a deadline too tight for the plan, the output lists the dropped milestones and their finish-line checks.

- **Wild: Morning card of what moved toward done** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: assumption: after an unattended night the user wants checks flipped, plan nodes changed, money spent and the one decision that needs them, in about ten lines, with unproven items first.
  Done when: after an unattended run, a card shows passed-check deltas matching `sampo goal status` before and after.

Next question: what happens to a half-finished goal when the user changes direction mid-run, and can the plan be forked or archived rather than discarded?
Next question: which goals in the closed-task history had a clear finish line in hindsight, so the finish-line compiler can be backtested on them?
