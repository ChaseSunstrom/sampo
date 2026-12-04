# Brainstorm — lens: deepen: reliability

- **Make done a lease with a re-verify probe** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: Kalevala must know "actually done rather than merely stopped" (gen-1 seed); the "done lease" idea exists but has no renewal mechanism. Reopened tasks and T-3841/T-3842 (prove passing on the start tree) show closes that were wrong. Each close stores its proving command and a TTL; the hourly tick re-runs cheap probes and reopens as a FIX when one goes red.
  Done when: a closed task whose test is later broken by a merge is reopened automatically within one tick, with the failing probe output attached.

- **Fix `task prove` in lanes: assert red on the start tree** — FIX — value 5 — effort S — risk low — category: reliability
  Why: T-3841/T-3842 prove reported "0 test file(s)" and passed a test that was red before the fix. A reliable plan is useless if its proof is hollow.
  Done when: in a `sampo lane new` lane, `task prove` on a no-op change fails with "no test files found" and on a real fix shows red-then-green.

- **Rebuild plan state from the world and diff it against the checkpoint** — FEATURE — value 5 — effort M — risk med — category: crash recovery
  Why: the pack's goal is carrying a plan across crashes and compactions. On every session step start, derive state from git, lanes, tasks and tower files, and diff it against the stored checkpoint. A mismatch is filed as a finding, not silently trusted.
  Done when: killing a session mid-step and deleting the checkpoint file still resumes at the correct step, with the diff printed.

- **Add a typed airlock between session steps** — FEATURE — value 4 — effort M — risk low — category: handoff
  Why: Kalevala sessions chain seed → missions → critique → drift → sweep; "a session that files nothing failed" exists, but the handoff is free text. A schema-validated output file per step (counts, filed ids, open questions) is rejected before the next step reads it.
  Done when: a step that emits malformed output is retried once, then held, and the next step never starts on it.

- **Pause the drive on a global outage without charging holds** — FIX — value 4 — effort S — risk low — category: reliability
  Why: "held after two failures" per tower means a network or API outage can wrongly hold every tower at once. Assumption: failures currently count regardless of cause. Classify them (provider 5xx, DNS, usage limit versus a real step failure) and only the latter count.
  Done when: a simulated outage across 4 sessions leaves 0 new holds and the drive resumes by itself.

- **Reap merged lanes on their own** — FIX — value 4 — effort S — risk low — category: reliability
  Why: 22 "unmerged" lanes, most of them already merged, refused every builder on 2026-11-07 (steers list). A reaper on the tick closes lanes whose tip is an ancestor of main.
  Done when: after a hand-close test fixture, the lane count drops to zero in one tick and the builder cap is unaffected.

- **Ship after every train, with a watchdog on staleness** — FIX — value 4 — effort S — risk low — category: reliability
  Why: GitHub got no code for roughly 10 hours because priority trains never ship. Add a "main ahead of origin by N hours" alarm in the scorecard that files a task.
  Done when: a priority train followed by an idle hour results in a push, and the scorecard shows staleness under a stated bar.

- **Seal a pre-mortem per Seed and score it at close** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: the pack asks what a wrong stop costs and has no record to score against. Each Seed lists the three likeliest failure modes, and at close a cold read marks which happened. This gives the stop rule a user-visible outcome signal, not just an exam.
  Done when: the scorecard prints pre-mortem hit rate per tower across at least 5 closed Seeds.

- **Rotate model and lens before holding a tower** — FEATURE — value 3 — effort S — risk low — category: resilience
  Why: two failures currently hold a tower. A first failure may be model-specific, so retry once on a different model or with the context compacted before a hold is charged.
  Done when: a tower that fails with model A and passes with model B is not held, and the swap is logged.

- **Run a canary tower: one synthetic goal through the whole climb nightly** — FEATURE — value 4 — effort M — risk low — category: self-test
  Why: the towers' gaps are discovered by users; a tiny toy repo with a known finished state, climbed end to end on a cheap model, catches driver regressions (like the unattended-climb gap in T-3843) before real towers do.
  Done when: breaking a step's prompt makes the canary fail the next nightly and file a FIX.

- **Wild: Fault-injection weeks — chaos monkey for the climb** — FEATURE — value 4 — effort M — risk med — category: chaos (wild)
  Why: the long-horizon tier plants faults (compaction, kill, limit pause) only at the end of the run. Randomly inject one into canary sessions continuously, and recovery rate becomes a tracked measure.
  Done when: the scorecard shows a recovery rate across at least 20 injected faults with no manual intervention.

- **Wild: A black-box flight recorder that replays any tower failure** — FEATURE — value 3 — effort L — risk low — category: forensics (wild)
  Why: you can't fix a crash-loop you can't reproduce. Record each session step's inputs (pack, seed, model, caps) so `sampo replay <step>` re-runs it offline against a stub model.
  Done when: replaying a held tower's failed step reproduces the same failure signature.

- **Wild: Two-key done — an independent cold twin must derive the same "finished" list** — FEATURE — value 4 — effort L — risk med — category: verification (wild)
  Why: Sampo wrote the plan and also judges completion, which is the same-author signal your steers reject. A separate tool-less child, seeing only the goal, writes what finished means. Sampo files the diff between the lists as gaps before declaring done.
  Done when: a tower marked done carries a twin diff, and a planted missing capability is reported as a gap.

- **Hold the machine awake only while a session is in flight** — FEATURE — value 2 — effort S — risk low — category: reliability
  Why: multi-day climbs die at suspend; an inhibitor held only for the session's lifetime survives a night without draining the battery.
  Done when: a laptop-lid close during a session doesn't kill it, and the inhibitor is released on exit.

Next question: Which failure classes of tower sessions (timeout, empty filing, malformed output, outage, wrong model) are the most common in the last 30 days, and which does the hold logic treat identically when it shouldn't?
Next question: When a closed goal is reopened by a lease check, who decides whether it's a regression or the goal itself changed, and is that recorded?
