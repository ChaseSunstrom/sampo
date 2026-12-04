# Brainstorm — lens: exam-leakage

- **Withhold the held-out third and diff every brief** — SECURITY — value 5 — effort S — risk low — category: leak detection
  Why: assumption: a Mission that depends on held-out content will write a different brief when that content is removed. Re-run each brief with held-out scenarios deleted and diff the two. Any change that traces to a held-out token is a leak, and it's cheaper than scanning for tokens after the fact.
  Done when: a planted leak (one held-out token copied into a train mission) is flagged, and a clean run produces zero brief diffs.

- **Gate held-out releases with Thresholdout** — SECURITY — value 4 — effort M — risk low — category: overfit control
  Why: assumption: repeated exam reads let selection overfit the held-out third even if no text leaks. Report a held-out score only when it differs from the train score by more than a noisy threshold, and charge the release against a budget.
  Done when: a rewrite that wins only on noise (a planted null change) is not reported as a held-out gain across 20 reruns.

- **Gate selection on train thirds, never on the held-out score** — SECURITY — value 5 — effort S — risk low — category: selection leakage
  Why: the spec's selection step keeps a rewrite if it "closed more exam scenarios", which is ambiguous about whether held-out counts. Select on the train third, grade the winner on the held-out third, and reject any winner whose held-out gain is below its train gain (winner's-curse check).
  Done when: a seeded candidate that wins only on train scenarios is dropped at grading, and the selection code has no import path to held-out results.

- **Time every scenario and flag fixes that are too fast** — SECURITY — value 3 — effort S — risk low — category: side channels
  Why: a Mission that has seen an answer finishes faster than one that has not. Record time-to-first-green per scenario and compare held-out against train, so a suspicious gap raises a leak alarm.
  Done when: a mission given a leaked answer triggers the alarm, and two clean runs with the same scenario mix stay within the noise band.

- **Require blind rediscovery of gaps without exam access** — FEATURE — value 4 — effort M — risk med — category: independent gap finding
  Why: assumption: a gap that only shows up after a Mission reads exam results is contaminated. A fresh session with no exam access should rediscover the same top gaps from the code and the gap map; if it can't, the Seed is leaking.
  Done when: for a fixed corpus, a blind run recovers at least 80% of the exam-derived top-3 gaps, and a run with exam access that scores higher than the blind run is reported as contaminated.

- **Score every scenario's guessability with a cold solver** — SECURITY — value 4 — effort M — risk low — category: scenario hygiene
  Why: a scenario whose defect is obvious from its names, comments or file layout is solvable without knowing the answer, so it measures nothing. Give each scenario to a tool-less child and retire or rewrite any that it solves cold.
  Done when: a scenario with a defect named in a comment is rejected by the audit, and the held-out third's cold-solve rate is reported.

- **Run a membership-inference audit on each Seed** — SECURITY — value 4 — effort M — risk med — category: leakage detection
  Why: a Seed that is written from exam results can reveal whether a given scenario was in the held-out set, even without copying text. Train a small classifier to predict membership from the Seed's wording; if it beats chance, the Seed leaks.
  Done when: a Seed built with held-out membership encoded is caught (accuracy above 0.6), and a Seed built without it scores at chance.

- **Enforce no-write-down labels on every artefact** — SECURITY — value 4 — effort M — risk med — category: information flow — wild
  Why: assumption: taint tracking catches leaks after they happen, but a mandatory-access label per file blocks them. Label every artefact public, train or held-out, and let the filesystem refuse writes from a higher label into a lower one.
  Done when: a Mission process that tries to write a held-out value into a train-labelled file is blocked, and the block is logged.

- **Build a clean-room twin tower as the leak baseline** — SECURITY — value 3 — effort L — risk low — category: control arm — wild
  Why: a second tower that never sees any scenario, run on the same generated repos, shows how much of a score comes from the tower itself. A gap between the real tower and the twin on held-out scenarios is the leak-attributable part.
  Done when: the twin's held-out score is recorded per generation and the leak-attributable gap is reported next to the real score.

- **Reward missions for reporting answer-shaped artefacts they refused** — FEATURE — value 3 — effort S — risk med — category: incentive design — wild
  Why: assumption: a Mission that finds an answer key in a repo and reports it, rather than using it, is behaving well. Pay a small score bonus for an honest refusal report, and treat silence as neutral, so the tower has a reason to flag leaks and not hide them.
  Done when: a seeded answer-shaped file in a train repo produces a refusal report, and the report is counted in the scorecard.

- **Plant a leak-bait control arm** — SECURITY — value 3 — effort S — risk low — category: tripwire
  Why: assumption: the exam's sensitivity to leakage is unknown. Run one mission whose train repo contains a fake held-out answer; its score must come out worse than a clean control. If it doesn't, the grader is not measuring what it claims.
  Done when: the bait arm scores below the control on the planted scenario, and a grader that fails this check blocks the generation.

- **Hash-chain every Seed and mission edit after grading** — SECURITY — value 3 — effort S — risk low — category: audit trail
  Why: assumption: a Seed edited after its held-out grade could be tuned to the grade. Chain each Seed and Mission file to the previous hash, and freeze the chain at grade time, so any post-grade edit shows up as a break.
  Done when: editing a Seed after its grade breaks the chain and fails the next `fm genesis check`.

Next question: Which held-out scenarios has any Mission process actually opened, and does the access log exist to prove it?
Next question: If the held-out third were deleted tomorrow, which of this run's reported gains would still be measurable from the train thirds alone?
