# Brainstorm — lens: proof of unattended work

- **Seal each unattended run with a witness bundle** — FEATURE — value 5 — effort M — risk low — category: proof
  Why: spec #6/#11 want work started without the user, but the only proof is what the agent says. Assumption: a run can write inputs, trigger id, diff hash, test output and exit codes to one hash-chained file.
  Done when: `fm witness <run>` re-verifies the chain offline and fails on any edited line.

- **Replay an unattended run from its witness** — FEATURE — value 4 — effort L — risk med — category: reproducibility
  Why: "does it do what the user meant" can't be checked after the fact without the inputs. Assumption: pinned tree hash plus recorded model calls are enough to replay.
  Done when: replaying a sealed run in a scratch clone yields the same diff hash, or names the first divergent step.

- **Run a second-reader audit of every overnight close** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: T-3841/3842 passed on the start tree for a test that was red before the fix; self-reports are not trusted. Assumption: a different model that sees only the diff and the brief can judge it.
  Done when: a planted vacuous-test scenario is flagged by the auditor and a legitimate one is not.

- **Verify a test was red before the fix, automatically, at close** — FIX — value 5 — effort S — risk low — category: proof
  Why: `sampo task prove` reported "start tree + 0 test file(s)" in a lane (T-3841, T-3842). Unattended work multiplies this error.
  Done when: closing a lane with a test that is green on the start tree is refused with that reason, in a fixture.

- **Print a per-domain unproven rollup on the morning card** — FEATURE — value 4 — effort S — risk low — category: honesty
  Why: gap map lists the "unproven rollup labelled everywhere" at weight 4. Assumption: domains are UI, data, docs, infra, perf, intent.
  Done when: the card lists each domain as proven, unproven or not touched, and a run with no evidence never shows proven.

- **Score the do-nothing night** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the spec includes "no request at all" scenarios, so false starts are as costly as misses. Assumption: a fake clock and event bus exist.
  Done when: a scenario with decoy events yields zero tasks and passes, while one real event yields exactly one.

- **Compare the night's claims with the machine's state** — FEATURE — value 4 — effort M — risk med — category: ops proof
  Why: units, timers and orders are "installed" by claim only. Assumption: `systemctl --user` is queryable.
  Done when: a timer the run said it installed but that was never enabled is reported as a mismatch.

- **Gate unattended closes on a claim-to-evidence map** — FEATURE — value 4 — effort M — risk low — category: close
  Why: `finish --claim` exists, but unattended runs have no reader to push back. Assumption: each claim sentence must link to an evidence id.
  Done when: a close with a claim lacking evidence is held as "unproven" instead of merged.

- **Hash-pin the exam answer key against agent writes** — SECURITY — value 4 — effort S — risk low — category: integrity
  Why: held-out scenarios only prevent overfitting if unattended lanes can't read or edit them. Assumption: lanes share a filesystem with the exam.
  Done when: a lane that tries to read the held-out key is blocked and logged.

- **Sample-audit unattended work by acceptance sampling** — FEATURE — value 3 — effort M — risk low — category: statistics
  Why: re-checking every run is costly. Assumption: a sample rate can be set per tier.
  Done when: a seeded defect rate of 20% is detected within N sampled runs at the stated confidence.

- **Wild: A dead-man's canary that proves the night happened** — FEATURE — value 3 — effort S — risk low — category: liveness — wild
  Why: a silent failure looks the same as a quiet night. A synthetic canary event per night must produce a known task.
  Done when: killing the watcher makes the canary miss and the morning card says "night did not run".

- **Wild: Adversarial twin tries to break each overnight result** — FEATURE — value 4 — effort L — risk med — category: red team — wild
  Why: proof is stronger when something tried and failed to refute it. Assumption: a local model can be asked to write one failing input.
  Done when: a planted flaw is found by the twin and the result is downgraded to unproven.

- **Wild: Watch the user's morning edits as a ground-truth label** — FEATURE — value 4 — effort M — risk med — category: feedback — wild
  Why: "does it do what the user meant" is best answered by what they changed next. Assumption: git diffs in the next hour are attributable.
  Done when: a revert of an unattended commit is recorded as a miss against its witness.

Next question: What does the user do first each morning with an unattended result, and which of these proofs would they read versus ignore?
Next question: Which unattended action classes are provably reversible, and who checks that claim?
