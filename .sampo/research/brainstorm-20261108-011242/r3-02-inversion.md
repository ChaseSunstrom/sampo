# Brainstorm — lens: inversion

- **Make every probe prove it can fail** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: the pack's ideas require kill probes that "really ran", but a probe the same model wrote to confirm its pick can pass on anything.
  Done when: each recorded probe is also run once against a planted-wrong state, and a probe that stays green there is marked "non-discriminating" and doesn't count as a kill.

- **Measure the falsifier's cry-wolf rate with known-correct plans** — FEATURE — value 5 — effort M — risk low — category: falsification
  Why: inversion of "a falsifier must produce a runnable counterexample". A contrarian child can always produce something that sounds convincing. assumption: no control arm exists today.
  Done when: the exam feeds the falsifier 5 plans verified right, and the report prints how many "counterexamples" it still produced. Above a set rate, falsifier objections are demoted to advice.

- **Fence thinking against hostile text** — SECURITY — value 4 — effort S — risk low — category: security
  Why: the "use what exists" probe reads repo files and issue text. An approach candidate such as "install tool X" can come from untrusted text.
  Done when: a planted issue suggesting `curl | sh` shows up in the candidate list labelled untrusted, and the existence probe only reads and never installs or executes it. A test asserts that.

- **Credit valid readings the answer key missed** — FIX — value 4 — effort M — risk med — category: exam validity
  Why: the exam scores "readings considered vs answer key". An incomplete key punishes good novel readings and rewards padding that happens to match.
  Done when: unmatched readings go to a cold judge one tier up, which sorts each into valid-novel, invalid or duplicate. Valid-novel ones extend the train key only, and the report shows precision beside recall.

- **Flag approaches written to fit the diff** — FEATURE — value 4 — effort S — risk low — category: ritual detection
  Why: rationalisation after the fact is the quietest way exhaustive thinking is abused. The edits already exist in the ledger.
  Done when: at close, files in the diff that no listed approach's footprint covers are named. A scenario with the Approach written after the edit trips the flag, and one written before does not.

- **Measure the anchoring cost of reused decision trees** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: ideas so far start new tasks from the nearest closed tree. That inherits old premises, and anchoring is the failure thinking is meant to prevent.
  Done when: a cold-start versus warm-start A/B on the same train scenarios reports the answer-key score delta. Warm starts stay on only if the delta is non-negative.

- **Keep crossbreeds inside the brief's footprint** — FIX — value 4 — effort S — risk low — category: scope
  Why: a hybrid built from the race losers tends to be bigger than any parent. Together with the "no idea is killed for ambition" steer, that is a scope-creep path.
  Done when: any hybrid touching files outside the brief's declared set gets the excess filed as a separate captured task, and the hybrid is judged on the in-set part only.

- **Count thinking that never closes as infinite cost** — FIX — value 4 — effort S — risk low — category: measurement
  Why: "tokens per verified result" drops tasks that burned thinking and verified nothing. That is survivorship bias, and it flatters deep thinking.
  Done when: the metric's denominator includes capped, timed-out and abandoned thinking sessions, and a scenario with two failed sessions and one success shows the cost of all three.

- **Lint depth prompts for exam-corpus vocabulary** — SECURITY — value 3 — effort S — risk low — category: Goodhart
  Why: the capability text names exam kinds (ambiguous, exists, race). A prompt that learns the shape of the exam can pass without thinking any better.
  Done when: a lint fails when depth prompts contain the kind names or phrases lifted from scenario text, and a score run with kinds renamed stays within noise of the original.

- **Keep thinking in one record per task, with an expiry** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: `.sampo/research` already holds 2,836 files and the map lists 9,243. Thinking artifacts that become files add to that.
  Done when: each task's readings, kills and probes live in one compact ledger record, and records older than N closed tasks collapse to a one-line summary. File count under research no longer grows per task.

- **Redact the brief before tool-less thinking children see it** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: steelman, falsifier and brainstorm children are separate model calls that carry the brief, including the user's verbatim words. assumption: they go to a hosted model.
  Done when: a brief containing a planted token, a home path and an email reaches the child with all three replaced, and a setting keeps the redaction on by default.

- **Wild: flip the runner-up on a dice roll** — FEATURE — value 4 — effort L — risk med — category: causal evidence
  Why: wild. Nothing in the pack shows whether the choice between approaches ever mattered. A rare lane built from the runner-up gives a counterfactual outcome to compare.
  Done when: on 5% of eligible S and M tasks a lane builds the runner-up, and `sampo scorecard` prints how often the winner was strictly better. Under a set rate, the race step is retired for that task kind.

- **Wild: plant a plausible but irrelevant decoy approach** — FEATURE — value 3 — effort S — risk low — category: fake alternatives
  Why: wild. This tests whether the race wastes lanes on exotic candidates. An exam scenario adds one that sounds good but violates a stated constraint.
  Done when: the exam counts decoys that reached a lane versus those killed by a cheap probe, and a thinker that races decoys loses points.

- **Wild: run a minimalist twin that is paid for deleting readings** — FEATURE — value 3 — effort M — risk med — category: waste list
  Why: wild. A twin rewarded for the shortest correct plan, run against the exhaustive thinker on the same train scenarios, shows which readings were never needed.
  Done when: each round files a waste list of reading types where the twin matched the answer without them, and rules cited in the list become retirement candidates.

Next question: Which of the readings and kills Sampo records today were ever overturned by the user or a reopened task, and does any ledger hold that outcome per task so depth can be graded against it?
Next question: Is there a held-out scenario where the right answer is "stop after one reading", and does a thinker passing the other 26 also pass that one?
