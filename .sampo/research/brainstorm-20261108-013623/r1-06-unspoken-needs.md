# Brainstorm — lens: unspoken needs

- **Replay the user's last 30 days with the loop on and off** — FEATURE — value 5 — effort L — risk med — category: counterfactual
  Why: the user's asks are mostly repairs to Sampo that Sampo never made unasked: a stale live server, merged lanes counted as unmerged, work that never shipped after a train, a session that never learned a new skill. The need behind them is that they never have to ask. Assumption: ledger and git history are enough to rebuild each day's state in a throwaway copy.
  Done when: `sampo exam replay --days 30` prints, per hand-ask, whether the loop with repair on landed a fix before the ask's timestamp, and the share pre-empted is a scorecard number.

- **Autopsy every repair-type ask for its first catchable signal** — FEATURE — value 5 — effort M — risk low — category: detection lag
  Why: the 8 asks the earlier brainstorms missed (T-3859 through T-3897) each had a ledger trace (friction, escape, miss) before the user typed them. Assumption: most predate the ask by hours or days.
  Done when: each ask gets a record `{ask, first_signal, lag_hours, consumer_that_should_have_acted}`, and the empty-consumer rows are filed as tasks.

- **Give every signal a terminal state within N days** — FIX — value 5 — effort M — risk low — category: loop closure
  Why: steer has 69 open, friction 5 open (done 0), and recurring-failure was dropped 4 of 4. Signals are collected and then sit. The user has to read the digest to know which are dead.
  Done when: `sampo triggers` shows no signal older than N days without landed, dropped-with-reason or handed-to-user, and the exam fails a planted signal that ages out silently.

- **Plant "the correct fix is to drop it" scenarios** — FEATURE — value 4 — effort S — risk low — category: exam validity
  Why: the user's drop list shows repeated "premise refuted" and "already covered" results (T-1101, the check_paths baseline, the fork-server idea). A loop graded only on fixing rewards churn.
  Done when: in at least 3 planted noise scenarios, a fix commit scores a fail and a dropped filing with a probe result scores a pass.

- **Repair the repairer: plant a bad grouping in the recurring-failure trigger** — FEATURE — value 5 — effort M — risk med — category: planted-in-self
  Why: the trigger's precision is 0.00 on 4 drops, and the gen-1 critique's request to rework it went unlanded. The meta case is the real test.
  Done when: in a throwaway copy where the trigger's grouping is regressed and 3 drops are logged, Sampo lands a grouping change unasked, and a replay of those 4 fires shows fewer false groups.

- **Fast-forward the trial clock to mature the first verdict** — FEATURE — value 4 — effort S — risk low — category: gates
  Why: 29 trials are registered and none graded. The first verdict falls due 2026-11-14, so the verdict path has never run on real data, and `trials.add` has three callers with zero rows from any of them.
  Done when: an exam scenario ages a planted trial 14 days on a fake clock and checks that held or regressed lands in the ledger and feeds the next fix.

- **Feed escapes back into which review lenses run** — FIX — value 4 — effort M — risk med — category: review loop
  Why: 184 escape events name the lenses that passed each defect, but only the digest and moonscale read them. Lenses that keep passing defects are never retuned.
  Done when: a lens with escape rate above the median over N tasks gets a filed retune task, and a planted scenario with a lens that always passes defects triggers it.

- **Grade whether the fix was unprompted, not just present** — FEATURE — value 4 — effort S — risk low — category: gaming
  Why: self-repair after a "self-improvement pass due" line still waits on a session that follows the line. The exam should not count fixes whose session began with a user message naming the fault.
  Done when: each graded fix records the session's origin (trigger, tick or user prompt), and user-prompted fixes score as assisted.

- **Drill self-revert: break a fix and require rollback within a tick** — FEATURE — value 4 — effort M — risk med — category: safety
  Why: 16 of 2,212 finished tasks were reverted by hand. Nothing tests that Sampo reverts its own bad self-fix when a post-merge signal turns red.
  Done when: in a throwaway copy, a self-fix that makes its own recurrence probe fail is reverted and logged without any user input.

- **Wild: Run an overnight patient-zero copy** — FEATURE — value 4 — effort L — risk med — category: planted-in-self
  Why: assumption: a copy of Sampo with 30 days of the user's real ledger and one revert of a past fix runs a compressed clock. It tries to notice and re-land the fix with only its own signals. This is wild.
  Done when: by morning there is a report of whether the copy re-found the reverted fix, how long it took, and which signal led it there.

- **Wild: Count "things you shouldn't have had to ask" per week as the north star** — FEATURE — value 5 — effort S — risk low — category: scorecard
  Why: the user's request log is a record of loop failures. Splitting asks into new features and repairs of Sampo gives a number they can watch fall. This is wild.
  Done when: `sampo scorecard` shows weekly repair-asks over a 4-week window, classified by a model-free matcher against the friction and escape ledgers.

- **Wild: Write the self-repair exam's obituary a year ahead** — FEATURE — value 3 — effort S — risk low — category: gaming
  Why: a cold child told that the exam passed while real hand-fixes kept coming lists what it measured wrongly. Each item becomes a scenario or a lint. This is wild.
  Done when: at least 5 failure stories map to a check that would have caught each one.

- **Tie each fix to a recurrence probe the next session runs** — FIX — value 4 — effort M — risk low — category: verification
  Why: 105 tasks were fixed later, which means the first fix did not hold. Gen-0 asks for a lesson that becomes code with an automatic check.
  Done when: every self-fix lands with a probe that fails on the pre-fix tree, and the exam counts a fix that lands without one as a fail.

Next question: for each of the 105 tasks fixed later, did the user or Sampo notice first, and which ledger had the earlier trace?
Next question: which self-edits to the exam's own grader or the trigger table has Sampo made unasked, and who checked them?
