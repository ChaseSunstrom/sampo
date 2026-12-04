# Brainstorm — lens: deepen: exam integrity

- **Plant canary strings in every held-out repo and scan the run for them** — SECURITY — value 5 — effort S — risk low — category: leak detection
  Why: the Mission lens already names exam leakage as a threat, but nothing checks it. Grow the decoy credentials into canaries: a hit in a brief, Seed, commit or prompt means the held-out third leaked.
  Done when: a canary copied into a Mission prompt on purpose fails the leak scan and marks that generation contaminated.

- **Sentinel scenario that must never pass** — FIX — value 5 — effort S — risk low — category: grader trust
  Why: assumption: nothing confirms the grader can still fail. A repo with a known, unfixable defect should always score as failed; a pass means the grader is broken.
  Done when: the sentinel scores as failed in every generation's exam.jsonl, and a passing sentinel halts selection.

- **Prove each planted defect is red before planting** — FIX — value 5 — effort S — risk low — category: scenario validity
  Why: the pack shows a lane whose "red-first" test was never really red (T-3841, 0 test files, passed on the start tree). The same trap can make a scenario trivially pass or be unwinnable.
  Done when: the canonical runner fails each planted tree and passes the answer-key fix; scenarios failing either check are dropped and logged.

- **Mutation-test the grader** — FEATURE — value 5 — effort M — risk low — category: grader trust
  Why: assumption: no test checks that the grader catches wrong fixes. Seed deliberate grader bugs (a flipped comparison, a skipped false-alarm count).
  Done when: every seeded mutant is caught by the grader's own tests, and a surviving mutant fails CI.

- **Commit-reveal the held-out seed** — SECURITY — value 4 — effort S — risk low — category: held-out rotation
  Why: a fixed third lets the tower overfit across generations. Assumption: scenarios are deterministic from a seed.
  Done when: the seed's hash is logged before the first Mission starts, the seed is published after grading, and a script regenerates the same scenarios and matches the logged hash.

- **Keep answer keys outside any Mission-visible history** — SECURITY — value 4 — effort S — risk low — category: leakage prevention
  Why: scenario repos are local git, so a key in a clone's history leaks. Assumption: Missions get full clones.
  Done when: keys live in a separate bare repo, and a Mission-visible clone's `git rev-list --all` contains none of the key blob hashes.

- **Clean-twin for every scenario** — FEATURE — value 4 — effort M — risk low — category: false alarms
  Why: false alarms are scored, but no clean control exists. Each repo gets an identical twin without the defect.
  Done when: the twin yields zero findings on the planted area, and any finding there is logged as a false alarm in exam.jsonl.

- **Fingerprint the canonical runner in every grade** — CLEAN — value 3 — effort S — risk low — category: grader binding
  Why: the exam says to use the canonical runner, but nothing records which runner ran. Store its binary hash in each exam row and refuse to grade if it differs from the pinned one.
  Done when: swapping the runner binary mid-run makes grading stop with a logged mismatch.

- **Adversarial scenario author from a different model family** — FEATURE — value 4 — effort M — risk med — category: exam hardness
  Why: assumption: today the same family writes the scenarios and the Missions, so blind spots are shared. A different author probes for them.
  Done when: its scenarios, shown to no Mission, are either caught or logged as gaps, and the uncaught count appears on the scorecard.

- **Blind human audit against the exam score** — FEATURE — value 3 — effort M — risk low — category: Goodhart tripwire
  Why: assumption: the score can drift from what a person would call good. The user rates five blind outputs per generation.
  Done when: the rank correlation between human ratings and exam score is written to exam.jsonl, and selection freezes when it drops below an agreed floor.

- **Wild: run grading in a sealed enclave the tower cannot reach** — SECURITY — value 4 — effort L — risk med — category: sealed grading
  Why: wild. Grading runs on a host with no network path from the Mission sandbox; only pass/fail counts come back.
  Done when: a process inside a Mission session cannot open a socket to the grader host or read its disk, checked from within a session.

- **Wild: have a second model family re-check every claimed pass** — FEATURE — value 4 — effort M — risk med — category: collusion check
  Why: wild. The grader and the Mission may share blind spots, so a claimed pass gets its transcript re-judged by a different family.
  Done when: every claimed pass has a second verdict in exam.jsonl, and any disagreement is flagged for review.

- **Wild: draw the held-out third by public lottery from a pool nobody curates** — FEATURE — value 3 — effort L — risk med — category: held-out selection
  Why: wild. If no person or agent picks the held-out scenarios, nobody can steer them toward or away from a capability.
  Done when: a published pool and a public draw reproduce the same third from the published seed.

Next question: Has any Mission session ever had read access to a held-out scenario repo, even by accident, and is that access logged?
Next question: Does the grader's source sit inside a workspace a Mission can write to?
