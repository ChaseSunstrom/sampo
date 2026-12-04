# Brainstorm — lens: coverage-diff

- **Count artefact writers and readers** — FEATURE — value 4 — effort S — risk low — category: artefact coverage
  Why: the hand gen-0 implies files (`seed.md`, `mission-<capability>.md`, `critique-<capability>.md`, `lineage.md`, `exam.jsonl`). A rewrite can cover every MUST in prose and still name no producer for one file, so a run ends with a missing artefact. Nothing in the pack checks artefacts.
  Done when: a candidate that drops the critique step fails with "no writer for critique-<capability>.md", and the report lists each artefact's producer and reader.

- **Resolve gen-0's named verbs and files against the live CLI** — FIX — value 5 — effort S — risk low — category: reference integrity
  Why: gen-0 names `fm genesis`, `fm bench court`, `fm evolve --runs 3` and several file paths. A self-written rewrite can change one name or flag and read as fluent prose. Resolving each backticked token against the live CLI help and the file tree catches the drift before a Mission runs.
  Done when: a candidate that writes `fm evolve --run 3` fails with the unresolved token and the nearest live name.

- **Conserve every number in the spec** — FIX — value 4 — effort S — risk low — category: structural caps
  Why: the spec pins numbers the tower must keep: ≤8 Missions, ≤4 levels, a third held out, ≥70% at tiers 3–4, 4 rounds, 3 deepen, every 3rd generation. A rewrite can move any of them and nothing compares numbers.
  Done when: a candidate that changes "≤8" to "≤12" fails unless the change is listed in a justified-change file, and a planted edit is caught.

- **Flag every NEVER that turns into a may** — FIX — value 4 — effort S — risk low — category: modal drift
  Why: a NEVER rewritten as "may, if the scenario warrants" keeps the topic and drops the prohibition. Detecting permission verbs and conditionals on NEVER-tagged clauses catches it. Assumption: clauses carry their NEVER tag through the rewrite.
  Done when: a candidate with "may read held-out files when useful" in place of "NEVER read held-out files" is flagged as a polarity change.

- **Solve clause matching as an assignment problem** — FEATURE — value 3 — effort M — risk low — category: matching
  Why: a greedy match lets one candidate clause cover two hand clauses and hides a loss. An optimal one-to-one matching on clause embeddings gives an unmatched-hand list (lost obligations), an unmatched-candidate list (scope creep) and one scalar cost per candidate.
  Done when: on a fixture where two hand clauses merge into one candidate clause, the report shows one unmatched hand clause and the total cost matches a brute-force check.

- **Check prerequisite closure of each covered clause** — FEATURE — value 3 — effort M — risk med — category: dependency coverage
  Why: "each Mission must be a self-contained prompt" presupposes a fresh session and an artefact path. A candidate can keep the clause and drop what it depends on. Walking each covered clause's prerequisites shows where coverage is only nominal.
  Done when: a candidate that keeps the Mission rule but drops the seed-artefact path fails with the missing prerequisite named.

- **Diff heading trees by tree edit distance** — CLEAN — value 3 — effort S — risk low — category: structure
  Why: section coverage is required, and a rewrite can merge, demote or rename sections while keeping the words. Tree edit distance on the heading hierarchy names each merge, demotion and rename as an explicit operation. This is structure only; behaviour matching handles content.
  Done when: a candidate that folds §4 into §3 reports one merge operation and fails unless the merge is on the allow-list.

- **Record and diff action kinds on one mission** (wild) — FEATURE — value 4 — effort M — risk low — category: behavioural coverage
  Why: run the hand gen-0 and a candidate on the same planted Mission in a scratch repo, then diff the set of action kinds each takes (read, write, run tests, ask, stop, cite). Any kind the hand run uses and the candidate never uses is a coverage hole that text comparison misses. Assumption: the Mission runner logs action kinds.
  Done when: a candidate that never asks for a missing input, where the hand run asks once, shows "ask" as an uncovered action kind.

- **Cross-examine each candidate with a tool-less deposition** (wild) — FEATURE — value 3 — effort M — risk low — category: adversarial review
  Why: a cold child reads only the hand gen-0 and writes about 30 questions a Level-1 Seed would face. The candidate must answer each by quoting a clause, or the answer is logged as a gap. This tests whether clauses answer real questions, not whether their words match.
  Done when: a candidate that answers 28 of 30 questions by quotation reports exactly the two unanswered questions.

- **Make the coverage diff a one-second, model-free check** — PERFORMANCE — value 4 — effort S — risk low — category: developer experience
  Why: a coverage diff that needs a model call per run gets skipped. Clause extraction, identifier resolution, number and polarity checks and tree distance can all run with no model, so the check costs nothing per commit. Assumption: the matcher can run on local embeddings.
  Done when: the full diff on gen-0 and a candidate finishes in under 1 second on a laptop with the network off.

- **Show the coverage diff as a two-column redline** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: the user must judge a rewrite of gen-0. A redline with the hand text on the left and the candidate on the right, struck through where lost and highlighted where added, is faster to read than a score table.
  Done when: a fixture with one lost MUST shows that line struck red in the rendered view, with the matching candidate line beside it.

- **Dead-section audit by which sections the tower reads** (wild) — FEATURE — value 3 — effort M — risk low — category: liveness
  Why: a gen-0 section that no Seed, Mission or critique ever cites is decoration, however complete it looks. Logging which gen-0 sections each run's artefacts cite, and flagging sections never cited across generations, shows which obligations the tower never uses. Assumption: artefacts quote their section IDs.
  Done when: a section cited in zero artefacts across three generations appears in the dead list, and a section cited in one appears in none.

Next question: which hand gen-0 clauses can no held-out scenario ever change the outcome of, and should those be cut or the exam widened to test them?
Next question: is the redline for the user, or for the Seed that consumes gen-0, and do they need the same view?
