# Brainstorm — lens: straw-man ledger

- **Ban unfalsifiable kill words** — FEATURE — value 4 — effort S — risk low — category: approach quality
  Why: assumption: kill reasons like "overkill", "complex", "brittle" or "hacky" can't be probed, so they act as straw-man glue. The pack's Approach section has no vocabulary check.
  Done when: a lint run on a ledger whose kill cell says "too complex" with no number, file or command fails, and the same cell rewritten as "needs 3 new modules; `fm graph blast` shows 41 dependents" passes.

- **Check that cited blockers exist** — FEATURE — value 4 — effort S — risk low — category: verification
  Why: assumption: a model can kill an option with an invented obstacle ("module X can't take a hook"). The exam's "exists" kind shows the opposite failure, a real option being ignored.
  Done when: a scenario with a kill reason citing a nonexistent function or file fails the ledger check with the missing name quoted, and one citing a real symbol passes.

- **Write kills as break-even inequalities** — FEATURE — value 4 — effort M — risk med — category: decision records
  Why: the "strongest version" of a rejected option is the condition under which it wins. A kill stated as "wins if N > 200 callers; today N = 14, measured by grep" can be re-checked later and falsified by data.
  Done when: each kill row carries a threshold, a current measured value and the probe command, and a re-check run flags a row when the value crosses the threshold.

- **Spend probe budget on the weakest kill only** — PERFORMANCE — value 4 — effort M — risk low — category: depth governor
  Why: the pack warns that an S task must not pay an L task's cost. A tool-less child ranks the kills by how little evidence supports them, and only the weakest one gets a real probe. Cost grows with doubt, not with the number of options.
  Done when: on 9 held-out scenarios, probe tokens per task fall versus probing every kill, while the rate of overturned choices does not fall.

- **Detect advocacy asymmetry between chosen and rejected options** — FIX — value 3 — effort S — risk low — category: ritual detection
  Why: the user's own lens definition names "ritual lists that all read alike" and "fake alternatives". A cheap tell is that the chosen option gets numbers, files and probes while rejected ones get one vague sentence.
  Done when: a ledger where the rejected rows have under a third of the chosen row's concrete tokens (numbers, paths, commands) is flagged, and the exam's good answer-key ledgers are not.

- **Reconcile kills across tasks** — FEATURE — value 4 — effort M — risk med — category: consistency
  Why: assumption: task A kills "use the existing cache" for reason R while task B, a week later, builds on that very option. Nothing compares ledgers across tasks today.
  Done when: filing a ledger that picks an approach another closed task killed, with the kill probe still valid, prints the earlier task id and requires a one-line reconcile.

- **Grade kill-reason correctness against the answer key** — FEATURE — value 3 — effort M — risk med — category: exam
  Why: the exam is scored on "readings/approaches considered vs answer key". An option that is listed for the wrong reason counts the same as one that is killed for the right reason, so a rigged race can still pass.
  Done when: the exam scorecard prints approaches-listed and reasons-matched as separate columns, and a scenario with a planted correct-for-wrong-reason ledger scores lower on the second.

- **Scale the ledger by tier** — CLEAN — value 3 — effort S — risk low — category: depth governor
  Why: the pack names S-task cost as a risk. S tasks get one row ("closest rejected alternative, one probe"), M gets the full ledger, and L adds a spike. An S ledger heavier than one row is itself flagged.
  Done when: S close receipts carry at most one ledger row, and an exam "obvious" scenario completes with no extra model call for the ledger.

- **Catch a smuggled rejected approach at close** — FEATURE — value 3 — effort M — risk med — category: drift
  Why: assumption: sessions list approach B as rejected and then ship a diff that is mostly B. The close compares the diff's shape (touched files, new modules versus edits) against the chosen row.
  Done when: a test fixture whose diff follows the rejected option makes close print the mismatch and require either a ledger edit or a revert.

- **Wild: keep an xfail witness for each killed approach** — FEATURE — value 3 — effort M — risk med — category: living kills
  Why: wild, assumption: a killed approach is encoded as a strict-xfail test that demonstrates its blocker ("approach B fails because the parser drops X"). When a later change makes it pass, the suite fails loudly and says the kill is obsolete.
  Done when: a fixture task commits one such test, and after the blocker is fixed in a lane the gate fails with "kill T-nnnn no longer holds".

- **Wild: replay rejected options against the choice on idle hardware** — PERFORMANCE — value 3 — effort L — risk med — category: counterfactual
  Why: wild. Weekly, sample closed S/M tasks, re-run the runner-up option in a lane, and record how often it would have scored at least as well. That straw-man rate is the one number that says whether kill reasons deserve trust.
  Done when: `sampo scorecard` prints a straw-man rate over at least 10 sampled tasks, with the sampling seed recorded.

- **Wild: stake each kill, then debit it when reopened** — FEATURE — value 2 — effort M — risk med — category: calibration
  Why: wild. Every kill gets a class (cost, correctness, blast radius, reuse, reversibility). When a task is reopened or followed by a FIX in the same files, the kill classes in its ledger lose weight. Classes that keep being wrong lose the right to end a debate alone and must run a probe.
  Done when: a per-class overturn rate is stored, and after a class exceeds its threshold its kills without a probe fail the lint.

- **Show the loser in the close receipt** — FEATURE — value 2 — effort S — risk low — category: legibility
  Why: assumption: users trust a choice more if they can see the strongest rejected option and why it lost. The receipt would print one line: "Runner-up: X, lost because Y (probe ran, exit 0)".
  Done when: a closed task's receipt contains that line, and a task with no ledger prints "no alternatives recorded" instead of staying silent.

Next question: Do kill probes run in reality, or are they recorded as plans, and is there a log line proving exit status for each one?
Next question: Of the last 50 reopened tasks, how many had a ledger at all, so the straw-man rate has data to start from?
