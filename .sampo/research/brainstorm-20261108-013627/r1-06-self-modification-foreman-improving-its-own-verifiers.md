# Brainstorm — lens: self-modification: Foreman improving its own verifiers

- **Mutate the verifier before trusting it** — FEATURE — value 5 — effort M — risk low — category: verifier self-test
  Why: the request is "proof beyond unit tests", and `bench guard --mutate` (T-3273) already flips comparisons in any Sampo module. Nothing yet points that at the verifiers themselves (`prove`, `check`, the close gates, the Ward).
  Done when: `sampo verify-selftest` mutates each verifier function, reruns its fixtures, and lists every survivor. A verifier with a survivor cannot give a "proven" label until a fixture kills it.

- **Require a red run on the start tree for every proof** — FIX — value 5 — effort M — risk low — category: proof integrity
  Why: `task prove` in lanes needs to assert red on the start tree (an earlier idea, still open). A passing check that was never red proves nothing.
  Done when: closing a task whose proof command also passes on the pre-change tree is refused, naming the command.

- **Pin the verifier a self-edit is judged by** — SECURITY — value 5 — effort M — risk med — category: self-edit safety
  Why: assumption: a self-edit to a gate, a template or the Ward is currently judged by the edited gate. That lets a change loosen its own judge, as the "can a plan loosen its own compiler?" question suggests.
  Done when: a lane that changes a verifier file is judged by the base-commit copy of that verifier. A test edits a gate to always pass and sees it still refused.

- **Keep a planted-defect corpus for the verifiers** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the user's rule says weakness-finding must use signals Foreman didn't author. The "bad twin fleet" and "no-op-solvable scenario" ideas exist but aren't one standing set.
  Done when: `sampo exam verifiers` plants N known defects (UI, data, docs-versus-code, infra, performance) and reports per-kind catch rate. A drop below the last run files a FIX.

- **Label every verdict with its weakest assumption** — FEATURE — value 4 — effort S — risk low — category: honesty
  Why: the request says unprovable things must be "labelled unproven". Verdicts today are a pass or a fail.
  Done when: each close receipt prints proven, proxy or unproven, plus the proxy used and the residual gap. A test has a UI-only claim come out "proxy: accessibility tree".

- **Turn each hand-fixed verifier miss into a verifier edit** — FEATURE — value 4 — effort M — risk med — category: learning loop
  Why: T-3436 and T-1101 were cases where the gate misjudged and a person found out later. Reopens and "premise refuted" drops are signal Foreman didn't author.
  Done when: a reopen or refuted drop files a task with a failing fixture, and the verifier edit lands only once that fixture is red then green.

- **Check docs against code with anchored citations** — FEATURE — value 4 — effort M — risk low — category: docs proof
  Why: README and MASTER.md carry counts, verbs and file names that drift (the SESSION_K 2→4 change is one example).
  Done when: a doc claim naming a verb, constant or path is hash-anchored, and `sampo doctor` fails with the claim's line number when the code moves.

- **Prove performance with a noise floor** — PERFORMANCE — value 4 — effort M — risk low — category: perf proof
  Why: `bench_hooks.py --runs 20` is a gate, but a tuner can chase noise. The earlier "measured, not built" drop (the 4.5% zygote) shows measurement already steers decisions.
  Done when: a performance claim needs a delta above the measured run-to-run noise with an interval printed. Anything inside the noise prints "unproven".

- **Gate verifier edits on a held-out fixture third** — SECURITY — value 4 — effort M — risk med — category: overfit guard
  Why: the standing rule is a train/held-out split for the exam. The verifiers have no such split, so a tuner can fit its own fixtures.
  Done when: a verifier change must pass fixtures it never saw, and the report shows the train and held-out catch rates side by side.

- **Wild: Keep a rival verifier that is paid to disagree** — FEATURE — value 4 — effort L — risk med — category: adversary — wild
  Why: assumption: a second, differently built checker (another model family, or a plain shell script) catches what the first shares a blind spot with.
  Done when: a different checker re-grades 1 in 10 closes, and any disagreement files a task with both verdicts.

- **Wild: Sweep the verifiers with a fault-injecting fake world** — FEATURE — value 3 — effort L — risk med — category: chaos — wild
  Why: assumption: gates are tested mostly on clean inputs. A fake clock, a full disk, a torn write and a missing binary would show which gates fail open.
  Done when: each gate runs under four injected faults and none returns "pass" on a fault it couldn't evaluate.

- **Wild: Replay the user's past corrections as a verifier exam** — FEATURE — value 5 — effort M — risk low — category: user-meaning — wild
  Why: the request includes "does it do what the user meant". Past corrections like the dropped T-1101 and the many "asked:" items hold the ground truth of what was meant.
  Done when: N past asks plus their corrections become scenarios, and the verifier's score on "did what was meant" is on the scorecard.

- **Show a verifier changelog the user can veto** — FEATURE — value 3 — effort S — risk low — category: transparency
  Why: the question about whether the user reads self-edit receipts says the gates carry the load. One line per verifier change is cheap to scan.
  Done when: the morning card lists each verifier edit with a one-line effect, and `sampo veto <id>` reverts it.

Next question: Which verifier has the highest rate of "passed, then hand-fixed later", and does the data to rank them exist in the close and reopen history?
Next question: Can a verifier self-edit ever be judged without any verifier the tower can write to, and what is the smallest immutable kernel that allows that?
