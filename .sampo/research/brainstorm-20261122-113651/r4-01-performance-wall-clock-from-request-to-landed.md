# Brainstorm — lens: performance: wall clock from request to landed

- **Make ask-to-builder a 60-second first byte** — FEATURE — value 5 — effort M — risk med — category: intake
  Why: the user asked that a request be done without running a command, and the lead still spends most turns on review, re-queueing and plan-gate retries; wall clock starts before the first builder.
  Done when: a scripted user ask produces a filed task and a live builder process in under 60s with zero user commands.

- **Compute plan-time conflict risk before any builder starts** — FEATURE — value 5 — effort M — risk med — category: conflict prevention
  Why: giant shared modules caused multi-hour conflict parks; launching builders into already-hot regions wastes wall clock before any code is written.
  Done when: no lane starts with predicted overlap on a hot module unless it has an explicit merge lease, and hot-module conflict parks drop to zero over N trains.

- **Serve merge status from a continuously rebased virtual trunk** — FEATURE — value 5 — effort L — risk med — category: conflict speed
  Why: 11+ lanes parked on conflicts in cli.py, train.py, lanes.py, core.py and MASTER.md, and a class red in all subset trees parked 16 lanes because merge truth only existed at train time.
  Done when: any active lane returns clean/conflict status against trunk plus parked lanes in under 10s, without waiting for a train.

- **Ship proof-carrying lanes that let land re-run only invalidated evidence** — FEATURE — value 5 — effort L — risk med — category: gate speed
  Why: gate mean was 153 min before improving to 9.2 min, and reds forced bisection across many lanes; full-suite re-runs are the dominant land cost.
  Done when: a lane with a valid proof bundle passes land with no full-suite re-run, and an invalid bundle is rejected at builder submit.

- **Stream review findings to builders before they return** — FEATURE — value 5 — effort L — risk med — category: one-shot
  Why: builders return, reviewers find issues, then fix rounds and second reviews happen; security fixes needed 2-4 rounds.
  Done when: deterministic and model review run from the first commit, builders see a findings stream pre-submit, and median first-commit-to-review-verdict is under 5 min.

- **Land on green shadow when proof and virtual trunk agree** — FEATURE — value 5 — effort L — risk high — category: gate skipping
  Why: wild — mean gate 153 min is mostly spent re-proving things the virtual trunk and proof bundle already establish; safe lanes should skip the full gate.
  Done when: a lane with valid proof and green virtual-trunk shadow lands without a full gate, every skip records the exact tests that would have run, and N skipped lands show zero regressions.

- **Decouple close and worktree reclamation from the land transaction** — FIX — value 5 — effort M — risk med — category: land reliability
  Why: land restarts dropped queued closes, leaving 60 merged lanes open and 10GB of worktrees; close should not extend land wall clock.
  Done when: kill -9 land after merge, then queued closes apply after restart with no duplicates and no merged lane remains open.

- **Auto-isolate class-wide reds as environment faults** — FIX — value 4 — effort M — risk low — category: flake speed
  Why: one flaky class from a shared cargo target parked 16 lanes, and a class red in every subset tree parked every lane because the search could not tell environment from lane fault.
  Done when: a class red in all subset trees triggers isolated replay within 5 min, records an environment verdict, and parks zero lanes for that signature.

- **Precompute guard verdicts for known command ASTs** — PERFORMANCE — value 4 — effort M — risk low — category: hook latency
  Why: 368 slow PreToolUse hooks today had a 1.2s state stage, 73 timeouts skipped notes, while idle cost was 44ms because of a stat walk over 3,500 brief files.
  Done when: p95 PreToolUse under load is under 50ms and no timeout skips a card note or test-first note.

- **Make reboot a no-op with a persistent supervisor** — FIX — value 4 — effort L — risk med — category: recovery
  Why: two reboots killed the land, 19 lanes of unsaved work, the brainstorm and the card loop; recovery required the lead to relaunch builders and re-read briefs.
  Done when: a reboot mid-train resumes land and all surviving builder lanes in under 60s without any lead tool call.

- **Start speculative builders on draft plans with two-phase apply** — FEATURE — value 4 — effort L — risk high — category: speculation
  Why: wild — lead plan-gate retries cost 3-4 refused rounds per M plan while builders idle; low-risk work can start before the plan is fully sealed. Assumption: most plan edits are local enough that draft work survives.
  Done when: 50% of low-risk tasks have at least one verified builder commit before plan-gate verdict, discarded speculative work costs under 5% of tokens, and nothing lands without a plan-hash match.

- **Run a zero-command day from one keystroke** — FEATURE — value 4 — effort L — risk high — category: zero-touch
  Why: wild — the user explicitly wants to ask something and not run a command, and wants rechecking and redoing minimized as much as possible.
  Done when: one keystroke from a clean queue files, builds, reviews, lands and closes all safe tasks without user commands, returning only exception lines.

Next question: what is the user-set wall-clock SLO for request-to-landed per task risk tier, so train size and gate skipping can be tuned to a number?
Next question: which 20% of lanes account for 80% of gate wall clock, and what is their changed dependency closure size?
