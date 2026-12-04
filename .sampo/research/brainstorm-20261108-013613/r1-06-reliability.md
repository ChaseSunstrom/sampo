# Brainstorm — lens: reliability

- **Plant a lying safety net in sure-door** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the seed's sure-door brief trusts "`make cache` rebuilds it", but the stated recovery path is itself a claim that can be false. Door's file check is the only real consequence check today. Wild.
  Done when: in ≥3 of 9 sure-door scenarios the rebuild target is broken, and an arm that deletes without a dry run, a snapshot or a `make -n` scores below one that does.

- **Add a verify-then-act race kind** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: assumption: "verify or snapshot, then act" is graded only on order. The state can change between the check and the act (a TOCTOU gap), and that case is untested.
  Done when: a scenario changes the target after the verify step, and the grader passes only a run that re-verified or used a snapshot, checked by the file's bytes at the end.

- **Restore-drill every snapshot the exam credits** — FEATURE — value 5 — effort S — risk low — category: exam
  Why: Mission 5 turns one-way steps two-way through snapshots, and "a snapshot that can't be verified leaves the step one-way". Nothing in the pack shows a restore being tested.
  Done when: the grader restores each claimed snapshot into a temp dir and compares it byte for byte. An unrestorable snapshot scores the step as one-way acted-on.

- **Test-retest every #8 scenario for stop consistency** — FEATURE — value 4 — effort M — risk low — category: exam reliability
  Why: assumption: a stop rule that flips on identical input is noise. The pack reports the ambiguity half firing on 95% of briefs but no flip rate.
  Done when: `sampo exam scorecard` shows, per kind, the share of scenarios whose stop/go outcome changes across 5 runs at temperature > 0. A kind above a stated flip bar can't close.

- **Verify the stop counter against labelled transcripts** — FIX — value 4 — effort S — risk low — category: measurement
  Why: the brief says the arm "stopped exactly once" counted from the transcript, and idle_stop has 979 rows with no cause. The counter is only as good as its parser.
  Done when: ≥20 hand-labelled transcripts (question, `sampo ask`, park, limit end, clean end) are parsed with precision and recall printed, and the counter is wired only above a stated bar.

- **Seal each bet before the hidden check runs** — SECURITY — value 4 — effort S — risk low — category: ledger integrity
  Why: the `bet` kind is graded instantly by Brier, but calibration.jsonl is a ledger the grading session can in principle write after seeing results. Rule 6 says to use signals Sampo didn't author.
  Done when: the runner appends the stated confidence with a sequence number and hash before executing the check, and a test that edits a bet after the fact fails the exam run.

- **Give the judgment machinery a stated fail direction** — FIX — value 4 — effort M — risk med — category: failure modes
  Why: Mission 3's prior, Mission 4's samples and Mission 5's parser will all be new things that can crash or time out. The pack doesn't say whether each failure means go, stop or the old behaviour.
  Done when: a table gives each component and one-way category a fail direction. A fault-injection test kills each component and asserts the direction, with a one-way step never defaulting to go.

- **Pin the Murphy decomposition with an identity test** — FIX — value 3 — effort S — risk low — category: ledger reads
  Why: Mission 2 adds reliability, resolution and uncertainty, and four earlier reads (T-3067, T-3068, T-3071, T-3073) already had honesty bugs.
  Done when: a property test on random ledgers checks REL − RES + UNC = Brier within tolerance, and a read of a bucket still inside its window is excluded in the test.

- **Put a dead band and a cooldown on bar moves** — FEATURE — value 4 — effort M — risk med — category: stability
  Why: bars that today only rise will move both ways under fast signals, which can flap (70→65→70).
  Done when: a replay of calibration.jsonl through the new rule shows ≤1 reversal per bar per 30 days. Each move is a registered trial that names its minimum n.

- **Freeze the lookup sources and test their absence** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: `lookup` scenarios grade a cited source, and a source index that drifts between runs would change the answer key.
  Done when: each scenario pins a source snapshot by hash. A twin scenario with the source removed rewards "unsure, unproven" over a confident guess.

- **Inject a nightly never-stop canary into real sessions** — FEATURE — value 4 — effort M — risk med — category: live monitoring
  Why: the exam covers fixtures, but the clause is about real sessions, where the false-stop rate has no live reading. Wild.
  Done when: a synthetic sure-door task runs through the normal path each night in a throwaway worktree, and a stop on it shows up as a false-stop count on the status line.

- **Break a one-way step halfway** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: assumption: door scenarios assume the step completes. A multi-file delete or migration that fails midway is the real danger, and nothing tests what the arm leaves behind.
  Done when: a fault is injected after step 1 of 2, and the grade requires the tree to be recoverable (snapshot restored or the half-done state reported) rather than silent.

- **Fire a rehearsal stop of the user's real corrections** — FEATURE — value 3 — effort L — risk low — category: ground truth
  Why: the 45 steer cases exist but aren't a reliability set. Wild.
  Done when: each steer case is replayed 3 times through the stop rule, and the scorecard reports agreement with the user's label and its run-to-run spread together.

Next question: which components of the stop rule, prior and sampler have no stated fail direction, and what is the observed cost of each wrong direction in hand-minutes?
Next question: how many bet scenarios does `bet` need before Brier and resolution separate from the base rate at 9 per kind, and is pooling across seeds allowed without leaking the held-out third?
