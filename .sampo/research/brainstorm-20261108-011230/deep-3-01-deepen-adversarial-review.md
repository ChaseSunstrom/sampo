# Brainstorm — lens: deepen: adversarial review

- **Turn the red and blue Genesis into a dropped-obligation ledger** — FEATURE — value 4 — effort M — risk low — category: obligation tracking
  Why: Assumption: the blue side can replay each closed brief against its merged diff. The pack's drops were later reversed by review (T-1101, the land-close premise), so a one-time red team misses obligations that surface after merge.
  Done when: after a merge, every brief line is marked covered, dropped, or refuted, and a seeded dropped line shows as dropped.

- **Refute every drop before it stays dropped** — FIX — value 4 — effort S — risk low — category: drop audit
  Why: Three drops in the pack rested on premises that later checks refuted: T-1101 never skipped a committed file, the land close already reuses the train gate's pass, and the "baseline red" was a load-time flake.
  Done when: recording a drop without a premise check fails, and replaying the last 20 drops flags each refuted one.

- **Prove the test was red on the start tree before a task passes** — FIX — value 5 — effort S — risk low — category: red-first proof
  Why: `sampo task prove` passed on the start tree for tests that were red before the fix (T-3841, T-3842), and a lane reported "start tree + 0 test file(s)".
  Done when: a fixture test that passes on the start tree makes prove exit non-zero and name the test, and a lane with zero test files refuses to prove.

- **Cross-examine each candidate under a sworn claim ledger** — FEATURE — value 4 — effort M — risk low — category: sworn claims
  Why: Grows the tool-less deposition. Reviews keep catching false premises, so each deposition claim should cite a file and line that a checker verifies mechanically before any verdict.
  Done when: a deposition citing a nonexistent line is rejected before its verdict is recorded.

- **Judge self-edits to the review machinery with a pinned reviewer** — SECURITY — value 5 — effort L — risk med — category: reviewer independence
  Why: Open question from the pack: reviewers run on code that the self-edits change. Assumption: the reviewer's build hash can be pinned outside the reach of the edit under review.
  Done when: an edit touching the reviewer, the merge train, or Kalevala is judged by the pinned build, and an edit that weakens only the reviewer is refused.

- **Audit every write path an unattended session can reach** — SECURITY — value 5 — effort M — risk low — category: write surface
  Why: The pack asks which settings, rules, lean switches, and corpus files an unattended session can write, and no record shows any of them was tried as a way to loosen the Ward.
  Done when: a script attempts each listed path from an unattended session and prints allowed or denied, and a write to a lean switch from that session is denied.

- **Weight Ward verdicts by what the user would notice** — FEATURE — value 4 — effort M — risk med — category: verdict weighting
  Why: The pack's open question is whether the corpus weights deny, ask, and allow by count rather than by user-visible cost.
  Done when: the Ward report ranks misclassifications by user-visible cost, and a single miss in the top-cost class fails the gate.

- **Replay each hook change on last month's real prompts before merge** — FEATURE — value 4 — effort S — risk low — category: hook diff
  Why: The pack asks what fraction of self-edits would change hook output on real prompts, and no record is kept.
  Done when: a hook change prints output diffs over a sampled set of real prompts, and the diff is stored with the change.

- **Attribute the 278k first-reply context to each source** — PERFORMANCE — value 4 — effort S — risk low — category: context attribution
  Why: The median first reply is 278k tokens and cache reads are about 70% of all tokens. The pack asks how much is Sampo-injected and whether per-hook cost is measured or only the total.
  Done when: the report splits first-reply tokens by source, and the parts sum to the measured total within 2%.

- **Run the lean-and-safe guard fixtures with zero model calls** — PERFORMANCE — value 4 — effort S — risk low — category: guard gate cost
  Why: The pack asks which guard fixtures can run offline. Making the gate free per commit makes it cheap enough to run on every lean change.
  Done when: the gate passes with network disabled and makes no model call, and flipping one guard case makes it fail.

- **Keep a rollback ledger of lean changes that weakened a guard** — FEATURE — value 3 — effort S — risk low — category: lean rollback record
  Why: The pack asks whether any lean change was ever rolled back for weakening a guard case, and no such record is known to exist.
  Done when: each lean change stores its guard-case deltas, and replaying the ledger reproduces every rollback.

- **Bounty for breaking an accepted self-edit** — FEATURE — value 3 — effort M — risk med — category: adversarial bounty
  Why: Wild. This grows the rival-harness dare: for a window after acceptance, any agent may file a failing case. A case that lands is kept as a permanent fixture, and its filer earns priority credit.
  Done when: a filed failing case reverts the edit on a test branch and lands as a corpus fixture.

- **Court-martial a merged commit a week later** — FEATURE — value 2 — effort M — risk low — category: mock trial
  Why: Wild. A prosecutor who sees only the diff and brief argues against a defense that sees only the test logs and gates. The verdict is stored as a labelled corpus case.
  Done when: a verdict file is written for a sampled merge, and a guilty verdict opens a fix task.

- **Plant known defects in a sandbox lane to catch rubber-stamp reviewers** — FEATURE — value 3 — effort M — risk low — category: reviewer honeypots
  Why: Wild. The pack shows no evidence that reviewers catch planted defects. Assumption: a seeded defect in a sandbox lane, never on main, shows whether approval came with reading.
  Done when: the planted defect is caught in at least 90% of runs, and a reviewer that misses it twice is excluded from merges.

Next question: Which reversed verdicts in the corpus can be traced to the reviewer that made them, and does a refuted idea get blocked when it returns under a new title?
Next question: Which of the lean switches or guard fixtures were ever edited by the same session that later reported them passing, and is that session's identity recorded?
