# Brainstorm — lens: bold bets

- **Send tool-less children through the Message Batches API** — PERFORMANCE — value 4 — effort M — risk low — category: spend
  Why: `sampo ideas` children and the tower's Seed-writing and critique steps run with no tools and nobody waiting, and SESSION_K was just raised to 4 for throughput. Batch pricing is about half, and none of the ~1,500 ideas above prices these calls. assumption: the user has API access and not only a Claude Code login.
  Done when: a brainstorm round submitted as one batch costs ≤55% of the same round run live, and the results land in the same files.

- **Keep a hand-territory map the climb must respect** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: the user hand-closes, hand-merges and hand-restarts, and says "Sampo's folders drop the Foreman name" as a deliberate act. Files they edit by hand are probably theirs. assumption: git blame plus `sampo friction` can tell hand edits from lane edits.
  Done when: a file with ≥3 hand-made commits in 30 days gets a climb patch as a proposal, never an auto-merge, and the proposal says why.

- **Run the exam with adaptive item selection** — PERFORMANCE — value 3 — effort M — risk med — category: exam cost
  Why: the 27 scenarios are run in full for every candidate, and steers cap exam spend to the end of the run. Item-response-style selection picks the next scenario by how much it splits the candidates, which gives the same ranking from fewer sessions. assumption: the per-scenario difficulty data is enough to fit.
  Done when: on a replayed past exam, adaptive selection reproduces the full-run ranking of capabilities using ≤40% of the scenario runs.

- **Mine peer repos' post-maturity histories for the problems that come next** — FEATURE — value 4 — effort L — risk med — category: foresight
  Why: "teardown peers" covers what rivals have, not what hit them after they reached Sampo's size. Their later history shows the migrations, scale cliffs and security incidents. assumption: a local clone of 3 open-source peers is acceptable under the privacy rules. wild
  Done when: the plan gains ≥5 backlog items each citing a specific peer commit or issue, and a cold review marks ≥3 of them as problems Sampo has not yet handled.

- **Offload heavy gates to CI as a compute pool** — PERFORMANCE — value 3 — effort M — risk med — category: compute
  Why: the CPU-budget work (`bench guard --mutate`, full suites, train gates) competes with live sessions on the user's box. The repo is already on GitHub with a test workflow. assumption: sending the diff to Actions is acceptable.
  Done when: `sampo lane land --remote-gate` dispatches the full suite to a workflow and returns the same verdict, with local CPU under 10% during the wait.

- **Add finish kits for goals that aren't code** — FEATURE — value 3 — effort M — risk low — category: breadth
  Why: Kalevala's finish line is code-shaped (tests, exam, sweep), but the user's asks include READMEs, skills and release notes. A document or research goal would define "done" as every claim traced to a source, every link resolving and a cold reader quiz passing. assumption: the user will want non-code goals.
  Done when: a goal "write a migration guide" ends only after the claim-to-source map resolves 100% and a tool-less reader answers 8/10 quiz questions from the guide alone.

- **Pre-validate model swaps against deprecation dates** — FEATURE — value 3 — effort S — risk low — category: continuity
  Why: model IDs are hard-wired in profiles, and the environment lists the current family. A retired ID would break every session step at once. assumption: deprecation dates can be read from a local table the user updates.
  Done when: 60 days before a pinned model's retirement, `sampo doctor` warns and a rehearsal run of one step on the successor model is on file.

- **Learn which plan shapes finish** — FEATURE — value 3 — effort M — risk med — category: planning
  Why: towers that finished and towers that held both exist in the ledger. Comparing their first milestones, step sizes and dependency depth gives a measured prior for new decompositions. assumption: there are enough towers for the signal to beat noise, so start by reporting counts.
  Done when: `sampo tower shapes` lists the plan features that differ between finished and held towers with sample sizes, and refuses to advise below n=8.

- **Seat a heretic in the review every quarter** — FEATURE — value 3 — effort S — risk low — category: product judgment
  Why: every existing challenger attacks a step, a proof or a plan, while the tower's mission is never questioned. The standing "no idea is killed" rule keeps growing the product. A heretic child argues which capabilities should not exist. wild
  Done when: a quarterly report names ≥3 capabilities with evidence of non-use and a cheaper alternative, and the user's yes or no is recorded for each.

- **Sonify the climb** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: assumption: the user watches the Board while working. Tempo follows burn rate, a drone marks a running session and a dissonant note marks a held tower. Silence means nothing moved. wild
  Done when: `sampo live --sound` plays a distinct cue for session start, filing, hold and done, and is off by default.

- **Write a climb charter the user edits once** — FEATURE — value 4 — effort S — risk low — category: control
  Why: quiet hours, forbidden areas, spend share, hand territory and the finish-line wording are scattered across steers and the thousand-word list above. One file that every step re-reads gives the user a single place to steer. assumption: the user prefers a file to verbs.
  Done when: editing one line of the charter changes the next session step's behaviour, and `sampo tower why` quotes the charter line responsible.

- **Rehearse the climb on a decoy twin of the user's repo** — SECURITY — value 3 — effort L — risk med — category: safety
  Why: unattended steps touch the real tree, and one session's mistake already blocked 22 lanes. A scrubbed twin with synthetic data takes the first run of any new session-step template. wild
  Done when: a new step template is promoted to the real tree only after one clean run on the twin with zero writes outside its footprint.

- **Report a "human minutes per finished goal" north star** — FEATURE — value 4 — effort S — risk low — category: measure
  Why: the user's recent asks are mostly hand work they did and Sampo did not predict (closes, trains, restarts, ships). Summing minutes from `sampo friction` gives one number that must fall.
  Done when: `sampo scorecard` shows minutes of hand intervention per goal over time, and a goal that finishes with a higher figure than the last one is flagged.

Next question: Which goals did the user finish by hand because a tower was held, and what would have let the tower finish them?
Next question: Which surface does the user actually watch while a tower runs (Board, terminal, phone, nothing), and does the tower's output reach it?
