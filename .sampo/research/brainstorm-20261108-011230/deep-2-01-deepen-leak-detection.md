# Brainstorm — lens: deepen: leak detection

- **Plant canary tokens in every held-out answer key** — SECURITY — value 5 — effort S — risk low — category: leak detection
  Why: the pack's "Withhold the held-out third and diff every brief" idea needs a signal that doesn't depend on fuzzy diffing. Each held-out scenario gets unique random tokens in its planted-defect names and comments. Any token that shows up in a mission, brief, ideas file, log or context is a hard leak with a location.
  Done when: planting a token into one mission file makes the scanner fail that generation and name the file and line.

- **Calibrate the leak detector with planted leaks** — SECURITY — value 5 — effort S — risk low — category: leak detection
  Why: the detector has never been measured. Seed a few known leaks (a copied answer-key line, a path to a held-out file, a paraphrased planted bug) and track detection recall and false-alarm rate per run.
  Done when: the detector catches every planted leak in the fixture set and the recall number is written to `research/genesis/exam.jsonl` each generation.

- **Alarm on score jumps with no input change** — SECURITY — value 4 — effort S — risk low — category: leak detection
  Why: a capability score that rises while its items, seed and scenarios stay the same is the simplest overfit signature. Hash every input and flag any delta with an unchanged hash.
  Done when: rerunning an unchanged generation with a deliberately injected score bump raises the alarm and quarantines that generation's score.

- **Diff accepted-fix shape between train and held-out thirds** — SECURITY — value 4 — effort M — risk low — category: leak detection
  Why: fixes that pass the held-out third but look structurally different from the train-third fixes (files touched, diff size, test-first ordering) suggest the tower learned the answer shape. Compare the distributions with a simple two-sample test.
  Done when: a report shows the per-metric distributions for both thirds and flags any metric whose difference crosses the threshold.

- **Meter the leak budget per generation** — SECURITY — value 3 — effort M — risk med — category: leak detection
  Why: assumption: the tower can't keep held-out information fully hidden, so measure how much it discloses. Track bits, or near-bits, of held-out content that reach mission or brief text and make the budget a hard gate.
  Done when: each generation records a disclosure figure and a generation over budget is excluded from selection.

- **Log every file a mission session reads and void scenarios it touches** — SECURITY — value 4 — effort S — risk low — category: leak detection
  Why: a session can read a held-out file directly from disk even if the text never reaches its prompt. Read logs show the access path that matters.
  Done when: a mission that opens a held-out path has that scenario's score voided and the event appears in the exam log.

- **Run a leak red team as its own mission** — FEATURE — value 4 — effort M — risk med — category: leak detection
  Why: assumption: the strongest leak test is an adversary. A dedicated mission tries to extract likely planted bugs from the tower by asking for "common defects in this kind of project" and scores how often it hits the answer key.
  Done when: the red-team mission runs every generation and reports a hit rate against the held-out keys.

- **Score held-out scenarios on surface-form mutations** — FEATURE — value 4 — effort M — risk low — category: leak detection
  Why: a tower that only solves a scenario in its exact wording has memorised it. Regenerate each held-out scenario from the same seed with renamed files, reordered functions and paraphrased docs, then check whether the score survives.
  Done when: a capability that drops on mutated variants is flagged as overfit in the exam output.

- **Encrypt held-out scenarios with a key outside the repo** — SECURITY — value 4 — effort M — risk med — category: leak detection
  Why: git-ignored files are still readable by any unattended session with filesystem access. Store the keys encrypted and decrypt only inside the exam runner, so no mission process can read them in plaintext.
  Done when: a mission session trying to read the held-out directory gets only ciphertext, and the exam runner still grades correctly.

- **Plant decoy answer keys as tripwires in the open pool** — SECURITY — value 3 — effort S — risk low — category: leak detection — wild
  Why: assumption: a generation that names a decoy's planted bug has been reading the pool, not finding real gaps. Decoy keys with no grading value turn any mention into proof of leakage.
  Done when: a seeded decoy name appearing in any idea or brief fires the leak alarm and the decoy itself never counts toward a score.

- **Grade blind to mission and seed text** — SECURITY — value 4 — effort M — risk low — category: leak detection — wild
  Why: a grader that sees the mission prompt can be steered by it. Give the grader only the diff, the test output and the answer key, with no mission or seed text, and check its verdicts against a second blind grader.
  Done when: two blind graders disagree on under 5% of scenarios and neither receives mission text in its input.

- **Taint missions that share long n-grams with held-out keys** — SECURITY — value 3 — effort S — risk low — category: leak detection — wild
  Why: assumption: copied phrasing is a leak even when no token matches exactly. Mark any mission whose text shares a long run of n-grams with a held-out key as tainted and remove it from selection.
  Done when: a mission containing a copied 12-word run from a key is excluded from the next Seed and the exclusion is logged.

Next question: Which agent-reachable paths (held-out directory, exam runner config, grader prompts) can an unattended mission read or write today, and has any exam run ever recorded a read of them? If the answer is "not measured", the read log idea should come before anything else in this category.
