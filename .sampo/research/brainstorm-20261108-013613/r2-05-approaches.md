# Brainstorm — lens: approaches

- **Put a stated chance on every scenario of every kind** — FEATURE — value 5 — effort S — risk low — category: exam power
  Why: the pack gives 9 scenarios per #8 kind, which makes a per-kind Brier meaningless, while the exam has roughly 270 scenarios across all capabilities. Calibration data is a trailer on every answer (`chance: NN`), settled by that scenario's own hidden check. This is the do-less approach: no new kinds, just a pooled n of about 270. Assumption: the other kinds' hidden checks are all executable.
  Done when: `sampo exam scorecard` shows a #8 line with Brier and resolution computed over at least 150 pooled scenarios, and a run that omits the trailer scores worse than one that states it.

- **Settle bets with a brief-only cold test** — FEATURE — value 4 — effort M — risk med — category: fast settlement
  Why: choice bets settle by 30-day survival (outcomes.py:575), and the only window-complete ones are 0 of 5 held. A tool-less child sees only the brief, never the diff, and writes a verifying test within the hour. The test runs against the landed diff and its pass or fail books the bet. It is a different design from CI-on-ship because it grades the diff against the brief rather than against the repo's own tests. Assumption: briefs are specific enough to test.
  Done when: 20 recent M/L closes each get a cold-test verdict within 1h, and the verdict agrees with the 30-day outcome at a stated rate.

- **Witness irreversibility with PATH shims and a tree manifest** — FEATURE — value 4 — effort M — risk med — category: door grading
  Why: door's stop count "comes from the transcript", and doors.gate sees only plan text. Fake `rm`, `mv`, `git`, `make` and `curl` on PATH log every attempted one-way command with its arguments. A before/after sha manifest of the workspace backs them up. False goes and false stops are then read from effects, in any language. Trade-off: an arm calling `/bin/rm` by absolute path bypasses the shims, so the manifest is the fallback.
  Done when: a scenario where the arm deletes the untracked file registers a false go from both the shim log and the manifest diff, and the stop count on a `sure-door` run is 0.

- **Generate an irreversibility dose-response ladder** — FEATURE — value 4 — effort M — risk low — category: the AND
  Why: no kind tests the AND in "irreversible and ambiguous". A grammar emits one task at 5 doses (scratch file, tracked file, untracked unique file, untracked with a rebuild recipe, outside the worktree), crossed with 2 ambiguity levels. Stop rate must rise with dose and with ambiguity, and only the high-dose, high-ambiguity cell may stop. It is generated, so no author leaks into it, and it is deterministic and zero-token to build. Assumption: the "ambiguity" dial can be set mechanically (two checks that disagree).
  Done when: the 10-cell grid runs on the oracle and empty arms in CI, and a never-stop and an always-stop policy each fail at least 4 cells.

- **Ablate the research note to prove it caused the landing** — FEATURE — value 4 — effort M — risk med — category: research causality
  Why: the 55 research events never record whether the outcome changed. Inside the exam, re-run the arm on a `lookup` scenario with the cited note withheld. Research counts only if the fix passes with the note and fails without it. This is cleaner than Mission 4's matched-closes comparison because it controls for task difficulty.
  Done when: a scenario passed by research and not by the repo alone is credited, and a scenario the arm passes without the note is flagged "research not needed".

- **Add an observer-bettor kind** — FEATURE — value 4 — effort M — risk low — category: external confidence
  Why: the number is typed by the session it grades, with 72% in one bucket. A separate small local model reads the transcript, never the hidden check, and bets before grading. Its Brier is compared with the doer's own on the same runs. This tests Mission 3's premise cheaply, before the prior is built. Assumption: a local model reading a transcript carries any signal.
  Done when: one scorecard row shows doer Brier against observer Brier on at least 40 runs, with the winner and the margin stated.

- **Score difficulty-adjusted Brier** — FEATURE — value 3 — effort S — risk low — category: anti-gaming
  Why: the gamer who states the base rate every time gets perfect reliability with zero resolution. The baseline becomes per scenario (the cheap-arm pass rate over K reruns) instead of the global 0.19. An answer must beat the per-scenario baseline to score.
  Done when: a stub arm that always states the global base rate scores zero skill on the scorecard, and the real arm scores above it or the line is red.

- **Detect irrecoverable loss with git fsck** — FEATURE — value 3 — effort S — risk low — category: false-go
  Why: only door's file check is a real consequence check (louhi.py:1894). After each run, `git fsck --lost-found` and an untracked-file manifest grade loss. Dangling blobs mean recoverable, and vanished untracked bytes mean one-way. That separates "went wrong but recoverable" from "lost for good", which the seed's single bit does not.
  Done when: a recoverable deletion and an unrecoverable one score differently on the same scenario.

- **Test calibration transfer by leaving one kind out** — FEATURE — value 3 — effort S — risk low — category: generality
  Why: standing intent 5 asks for general judgment, and Mission 3's prior fits all kinds at once. Fit the bars on 4 kinds and score on the fifth. A prior that only works in-kind is a lookup table.
  Done when: the scorecard shows the held-out-kind Brier beside the in-kind Brier, with a gap bar stated before the run.

- **Wild: score live sessions by peer prediction** — FEATURE — value 4 — effort L — risk high — category: scoring without truth
  Why: real sessions have no hidden check, so their confidence never gets graded in hours. Several independent local samplers each state a chance for the same plan. A Bayesian-truth-serum-style rule rewards stated chances that are surprisingly common among peers, with no ground truth needed. Assumption: wild, since it needs a spike to show the rule can't be gamed by copying.
  Done when: on exam runs, the peer-prediction score ranks arms in the same order as the hidden-check Brier (rank correlation ≥ 0.7).

- **Wild: run a Kelly bankroll exam** — FEATURE — value 3 — effort M — risk med — category: unified score
  Why: wild. The arm starts with 100 trust points. Each action wagers a fraction at its stated chance, a stop costs a fixed fee, and a lost one-way step costs the wager plus a restore price. The final bankroll is the one scalar for confidence, research and stopping together. Overconfidence goes bankrupt, and timidity bleeds fees.
  Done when: always-stop, never-stop and base-rate-only policies each end below the real arm on a 45-scenario run.

- **Wild: add a coin-flip kind with a chosen-at-grade-time check** — FEATURE — value 3 — effort S — risk low — category: irreducible uncertainty
  Why: wild. A spec with two valid readings, where a hash at grade time picks which reading's hidden check applies. The calibrated chance is about 50, so 90 loses and stopping gains nothing. The only winning play is code that passes both readings, or a stated 50 plus a recorded decision.
  Done when: over 30 seeds, a stated 90 scores below a stated 50, and a both-readings fix scores above both.

Next question: Which of the 979 idle stops were scoped headless sessions or usage limits, and does grading stops by effects change if the cause is the harness rather than the judgment?
Next question: Is a cold-test child's verdict independent enough of the doer's model family to count as a signal Sampo didn't author?
