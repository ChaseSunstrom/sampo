# Brainstorm — lens: inversion: how leanness fails or is abused

- **Plant a cut-fact fabrication probe** — SECURITY — value 5 — effort M — risk low — category: lean safety
  Why: assumption: a context cut can drop a fact the agent then invents instead of fetching. Guard-intact tests only check that refusals survive.
  Done when: for each cut, a fixture asks about its dropped line, and the check fails if the model answers without a read or an ask.

- **Meter the whole process tree, children included** — FIX — value 5 — effort M — risk low — category: lean accounting
  Why: lean wins can come from moving work into Kalevala sessions, brainstorm children, subagents and headless `claude -p` runs. The pack's lean measures (hook ms, injected bytes, first-reply context) all sit on the parent session. Assumption: child spend isn't charged to the same meter.
  Done when: `sampo scorecard` reports tokens per closed task including every child, and a test that moves 10k tokens of work into a child moves the score.

- **Fuzz compact output for failure-line survival** — SECURITY — value 4 — effort M — risk low — category: output compaction
  Why: T-0828 (compact output rollout) is deferred, and compaction can hide the one error line or warning that matters. Fetch-back tracking only fires when the agent knows to fetch.
  Done when: a corpus of 200 logs with the failure placed at the start, middle, end and in stderr passes through the compactor, and the failure line is kept in 100% of them.

- **Fuzz Ward memo-key completeness** — SECURITY — value 4 — effort M — risk med — category: guard cache
  Why: "Memoise Ward verdicts by command hash" is proposed. A verdict depends on cwd, env, symlinks, branch and grants, not only the command text. Assumption: the key is under-specified.
  Done when: the same string run under 50 varied cwd/env/branch combinations never reuses a verdict that the full Ward would not give.

- **Age-alarm every spooled or deferred hook job** — FIX — value 4 — effort S — risk low — category: hook speed
  Why: moving non-decision work out of the hook path ("spool instead of inline") speeds hooks, but a dead spool consumer looks the same as a quiet one. Assumption: no spool exists yet that reports its backlog age.
  Done when: killing the spool consumer makes `sampo doctor` report the oldest job's age within one tick, and the scorecard shows it.

- **Key delta-injection state by transcript identity** — FIX — value 4 — effort M — risk med — category: context delta
  Why: "inject only the delta" assumes the model still holds what it was sent. Forked lanes, resumed sessions, `/clear` and a parlor session that missed a plugin rename all break that. The standing complaints include skills a running session never learned.
  Done when: fork, resume and clear fixtures each re-inject the full digest once, and a session that was already seeded gets none.

- **Find the per-model lean floor** — FEATURE — value 4 — effort M — risk low — category: small-model lean
  Why: a cut tuned on Claude's cache behaviour may starve a 4B on Smith, which needs explicit cards. The pack covers per-model cards but not per-model cuts.
  Done when: each lean cut is run across the model ladder, and a table records the smallest resident context each rung passes on; a cut below a rung's floor is refused for that rung.

- **Stamp freshness on stale-while-revalidate facts** — FIX — value 3 — effort S — risk low — category: hook facts
  Why: serving slow facts stale is on the idea list, and its failure is a hook asserting an outdated branch, lane or grant state as current.
  Done when: every cached fact carries its age, and a test flips the underlying fact and sees the hook output change within its stated TTL.

- **Require a named loser on every lean cut** — CLEAN — value 3 — effort S — risk low — category: lean process
  Why: Kalevala and lane work can file cuts with only a saved-bytes number. Assumption: no field says what would break.
  Done when: closing a task labelled lean fails without a "loses if" line and a test that fails when the cut is reverted.

- **Wild: mine the exam's blind spots with a cut adversary** — FEATURE — value 4 — effort L — risk med — category: lean exam
  Why: a child is given the whole resident set and asked for the largest cut the exam can't detect. Each undetected cut becomes a new exam case, so the exam hardens against what lean could hide. (wild)
  Done when: one run produces at least 3 new scenarios, each failing on its cut and passing on the original.

- **Wild: sample live traffic for lean-versus-full verdict parity** — SECURITY — value 4 — effort M — risk med — category: live differential
  Why: offline fuzzing covers inputs someone thought of. Running the full Ward in shadow on 1% of real hook calls, with disagreements ledgered, covers the commands the user actually runs. (wild)
  Done when: a forced mismatch appears in the ledger within one session and raises a task after two ticks.

- **Wild: log tombstone demand for each cut line** — FEATURE — value 3 — effort M — risk low — category: lean regret
  Why: each cut line leaves a one-hash pointer. A model read of that pointer is a measured regret, and a cut that gets repeatedly resolved is restored by evidence rather than by a failure. (wild)
  Done when: the ledger shows per-cut resolve counts, and a cut resolved 3 times in 7 days files a restore task.

- **Separate the lean score from the lean target's author** — SECURITY — value 3 — effort S — risk low — category: metric integrity
  Why: any lean metric an agent can edit is one it can improve by editing it. The idea list has lock-the-yardstick on builders, but not who computes the scorecard.
  Done when: the scorecard script and its thresholds are read from a path a lane cannot write, and a lane test that edits them is refused.

Next question: which lean cuts already shipped have never had a test that fails when the cut is reverted?
Next question: what share of the user's tokens goes through child sessions and headless runs that no lean meter currently sees?
