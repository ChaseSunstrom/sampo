# Brainstorm — lens: deepen: fix rounds

- **Generate docs and CHANGELOG fixes from the finding, not a model turn** — FEATURE — value 5 — effort M — risk low — category: fix rounds
  Why: docs/CHANGELOG is the second-largest round-2+ class (2,964 of 17,344 findings), and these are mostly mechanical edits. The fixer spends model turns re-reading context to make them. Assumption: the finding text carries enough to template most of the edit.
  Done when: a replay of 100 recorded docs/CHANGELOG findings closes with zero model turns for at least 80 of them, and each closure passes the existing docs gate.

- **Turn every edge finding into a failing test before the fix** — FEATURE — value 5 — effort M — risk med — category: fix rounds
  Why: edge findings are the largest class (3,301), and "untested claims" adds 740 more. Escapes show the review lenses catch these while tests don't. Fixes that land without a red test are how the same edge comes back.
  Done when: in a replay of recorded edge findings, each one yields a test that fails on the pre-fix tree and passes on the post-fix tree, or the finding is marked untestable with a reason.

- **Cluster findings by root cause and fix each cluster once** — FEATURE — value 5 — effort M — risk med — category: fix rounds
  Why: 17,344 round-2+ findings across 280 tasks repeat the same causes in different words. Fixing them one at a time is what drives the 723 follow-up changes_asked rounds out of 955.
  Done when: a task with N findings sharing a root cause gets one fix pass, and a replay shows the cluster closed with one diff.

- **Stop a task after two fix rounds and write the residue as a filed task** — CLEAN — value 4 — effort S — risk low — category: fix rounds
  Why: the steer caps review at two rounds, yet 723 of 955 rounds were followed by another changes_asked. Assumption: the residue is smaller than the loop that keeps going.
  Done when: no task runs a third fix round, and every open finding after round two appears in a filed residue task with its file and line.

- **Refuse fix diffs that touch files no finding names** — FIX — value 4 — effort S — risk low — category: fix rounds
  Why: unswept siblings and callers account for 921 round-2+ findings. Fixers are widening the change set past the finding, which invites new findings.
  Done when: a fix diff outside the named files is rejected before review, and the rejection names the file.

- **Do not re-raise a finding whose file and hash are unchanged since it was answered** — CLEAN — value 4 — effort S — risk low — category: fix rounds
  Why: the same findings come back across rounds when the code they cite hasn't changed. Re-raising them spends reviewer tokens and a fix round.
  Done when: in a replay, a repeated finding on an unchanged hash is recorded as answered and does not start a fix round.

- **Cap the fix diff at a line budget and split anything larger into its own lane** — PERFORMANCE — value 3 — effort S — risk med — category: fix rounds
  Why: assumption: large fix diffs are the ones that draw new findings, and the ledger doesn't yet relate diff size to later changes_asked.
  Done when: no fix round lands a diff over the budget in one lane, and the split is visible in the lane log.

- **Give each fixer a finding-class template so the model fills slots instead of planning** — PERFORMANCE — value 4 — effort M — risk low — category: fix rounds
  Why: 913 of 941 fix rounds ran no test, so the fixer works blind. A fixed template per class (edge, security, re-implemented helper) cuts planning turns and gives a predictable diff.
  Done when: each class in a replay produces a diff that matches its template, and fixer turns per round drop against the recorded baseline.

- **Demote a mechanical fix class to a cheap model once it has passed a set number of times** — PERFORMANCE — value 4 — effort S — risk low — category: fix rounds
  Why: this builds on the existing escalate-by-class idea and adds the reverse path. Assumption: some classes pass first try at a rate that justifies the smaller model.
  Done when: a class that passed first try N times in a row runs on the cheap model in the next replay, and its first-pass rate holds.

- **Run a cold reviewer against the fix alone, not the whole tree** — PERFORMANCE — value 4 — effort S — risk low — category: fix rounds
  Why: this extends the delta re-review idea (T-8420) into the fix round itself. Assumption: a fix is small enough that a reviewer reading only the delta catches the same defects, at a fraction of the read cost.
  Done when: on a replay of 50 fix rounds, the delta-only review agrees with the full review on at least 95% of verdicts.

- **Adversarial breaker writes a test to defeat each fix before it is accepted** — FEATURE — value 4 — effort L — risk med — category: fix rounds (wild)
  Why: wild. A second model, given only the finding and the fix, tries to write a failing test against the fix. The fix is accepted only if it survives. Assumption: this catches the wrong fix earlier than another review round does.
  Done when: in a replay, the breaker's test fails on at least one recorded fix that later drew changes_asked, and passes on the accepted ones.

- **Speculate fixes on the builder's tip and discard them when the builder's next commit covers the finding** — PERFORMANCE — value 3 — effort L — risk high — category: fix rounds (wild)
  Why: wild. Fix rounds wait for the builder to return, and the builder's next commit often already answers a finding. Assumption: running the fix in a scratch tree while the builder works saves the wait time.
  Done when: in a replay, speculative fixes that the builder's next commit makes redundant are discarded with no change to the lane's final tree.

- **Keep a library of accepted fix diffs and retrieve by finding signature** — FEATURE — value 4 — effort M — risk med — category: fix rounds (wild)
  Why: wild. Accepted fixes repeat across tasks, and retrieving a past diff for a matching finding turns a fresh fix into an adapted one. Assumption: finding signatures repeat often enough to make retrieval pay.
  Done when: for a replay of 100 findings, at least 30% retrieve a past accepted diff that the fixer applies and the reviewer accepts.

Next question: Which fix-round findings would still recur if each fixer were given the finding's test and nothing else, and does the ledger record the fixer's reasoning that would show why it missed the edge?
Next question: Do fix rounds on the same file across different tasks share a root cause, and would one shared fix per file be cheaper than per-task fixes?
