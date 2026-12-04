# Brainstorm — lens: one-shot quality: fewer review rounds, fewer escapes, class-level fixes

- **Kill the tool-less fixer's blindness: give every fix round a scratch test run** — FIX — 5 — S — risk low — category: one-shot quality
  Why: 913 of 941 fix rounds ran no test because FIX_TOOLS has no shell (lanepilot.py); 723 of 955 were followed by another changes_asked. Assumption: a sandboxed, allowlisted test command is safe for a fixer.
  Done when: a fix round whose diff touches a file with a known test returns a pass/fail line in its reply, and the changes_asked-after-fix rate drops in the next 50 lanes.

- **Make the builder run its own class sweep before it reports** — FIX — 5 — M — risk med — category: escapes
  Why: fix rounds found "unswept siblings/callers" 921 times and "edge" 3,301 times; T-8636 proposes a sweep log, but nothing forces the sweep before the first review. Assumption: a grep-based sibling scan from the diff's changed symbols is cheap enough to run pre-review.
  Done when: a builder report lists every sibling/caller of each changed symbol with a hit or "none", and round-2 "unswept siblings" findings fall to near zero on the next batch.

- **Turn each repeated refusal into a generated regression test** — FEATURE — 5 — M — risk low — category: escapes
  Why: 64 tasks hold 72% of 4,730 gate refusals, each repeating 125–133 times; 163 escapes were found later by review, and about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case. Assumption: refusal signatures are stable enough to key a test on.
  Done when: any refusal signature seen three times produces a test file that fails on the old code and passes after the fix, checked by a red-first run.

- **Run whole-tree scanners in the lane, not after merge** — FIX — 5 — M — risk med — category: escapes
  Why: 95 lane_train_red, 43 trunk_red_shape and 100 postmerge_inherited escapes come from whole-tree classes deferred by SHAPE_WALL_S=900; REPO_SHAPE and LIVE_SCANS miss 73 scanners. Assumption: the affected-test set from the import graph (T-8455) is small enough to run inside the lane budget.
  Done when: a lane touching a file a whole-tree scanner reads fails inside the lane on a seeded violation, and postmerge_inherited escapes drop to zero in the next sample.

- **Generate the hand lists from the code they mirror** — CLEAN — 4 — S — risk low — category: drift
  Why: REPO_SHAPE and LIVE_SCANS are hand lists that drifted from 73 scanners; "hand lists not checked against their constants" is a recorded escape class. Assumption: each list is derivable by scanning for the scanner's signature.
  Done when: a test fails if a scanner exists in the tree and is absent from the generated list, and the test is red when a scanner is deleted from the list by hand.

- **Enforce one verdict schema across builder, fixer and reviewer** — CLEAN — 4 — M — risk low — category: contracts
  Why: "builder contract text drifted from the constant the pilot reads" and 381 builder reports never returned; close:audit (1,582 refusals) and close:fields (586) fail because the builder's report doesn't carry its fields. Assumption: a single typed schema can be shared by the prompt text and the parser.
  Done when: the builder prompt is rendered from the same schema the pilot parses, and a schema-breaking edit fails the suite before any lane starts.

- **Re-run a fix's own failing test before accepting the fix** — PERFORMANCE — 4 — S — risk low — category: rework
  Why: 913 of 941 fix rounds ran no test, so a fix is accepted without proof it addresses the failing case. Assumption: the failing test name is recorded on the originating finding.
  Done when: a fix round is refused unless the named failing test passes after the diff, and the next 50 fix rounds each show a before-and-after result.

- **Put the close-field drafter in front of the refusal** — PERFORMANCE — 4 — S — risk low — category: close paperwork
  Why: close-field gates (why_not_caught, red_green, lesson, docs) cost 409 h, and drafting runs only after the refusal; diff-based drafting is already a card idea. Assumption: the diff carries enough signal to draft the WHY-NOT-CAUGHT line.
  Done when: a lane whose close draft is accepted at first pass shows zero close:fields refusals in the next batch of landed lanes.

- **Wild: Pair every builder with a shadow reviewer that attacks its tests first** — FEATURE — 4 — M — risk med — category: adversarial review — wild
  Why: 163 escapes were caught by review lenses, not tests, and about 208 WHY-NOT-CAUGHT lines say no test covered the case. Assumption: a tool-less reviewer can write one hostile test per changed behaviour from the diff alone.
  Done when: for each landed lane, the shadow reviewer's test either passes on the builder's tree or is filed as a finding, and the escape count from lanes it covered is compared to a control group.

- **Wild: Mutation-test the builder's own change before review** — FEATURE — 4 — M — risk low — category: test quality — wild
  Why: 28 tasks passed on tests whose only path to behaviour is a mock; the escape classes "guard spellings" and "mocks only" show tests that pass without exercising the change. Assumption: a mutation run on the changed lines is affordable inside a lane.
  Done when: a changed line whose mutant survives the lane's tests blocks the close with the surviving mutant named, and surviving-mutant lanes show fewer later FIX escapes.

- **Wild: Give the one-shot rate a hard floor and a stop line** — CLEAN — 3 — S — risk low — category: metrics — wild
  Why: one-shot rate is 34.6% (234 of 676) and a shown lesson makes no measurable difference (33.7% vs 36.3%); no metric currently blocks a regression. Assumption: a one-shot rate measured per class can gate the planner.
  Done when: the planner refuses a class whose trailing one-shot rate falls under a set floor for two weeks, and the refusal names the class.

- **Wild: Let a builder ask one question mid-lane and get a grounded answer from trunk** — FEATURE — 4 — M — risk med — category: rework — wild
  Why: 146 criteria edits and 53 back-stages happened after a lane started, so ambiguity surfaces late. Assumption: a trunk-grounded answer can be generated without a lead turn.
  Done when: a builder's clarifying question returns an answer citing a trunk file and line, and the criteria-edit count after lane start drops.

- **Wild: Score every review lens by how often its finding survived to a later FIX** — FEATURE — 4 — S — risk low — category: reviewer quality — wild
  Why: 17,344 round-2+ findings are spread across edge, docs, security, siblings and untested claims; no lens is scored for precision. Assumption: a finding that later ships as a FIX is a true positive, and one never fixed is a false alarm.
  Done when: each lens has a published precision number over the trailing 30 days, and a lens below a floor runs only on risk-tagged lanes.

Next question: Which of the 17,344 round-2+ findings were true defects that a test later reproduced, and would a "reproduce before fix" rule have caught them at round 1?
