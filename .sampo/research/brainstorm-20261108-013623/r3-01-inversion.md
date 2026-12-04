# Brainstorm — lens: inversion

- **Give every trial a control group** — FIX — value 5 — effort M — risk low — category: trials
  Why: the pack shows 29 trials due from 2026-11-14 on a 14-day window and "fixes held" at 0. Most failures never recur whether or not they are fixed, so "held" will read green by default. assumption: the ledgers hold enough unfixed failure classes to estimate a natural recurrence rate.
  Done when: `sampo trial` prints, beside each verdict, the 14-day recurrence rate of comparable failure classes that got no fix. "Held" is only awarded when the fixed class beats that rate, and a replay of the 29 rows shows at least one that flips from held to "no evidence".

- **Plant a wound that emits no signal** — FEATURE — value 5 — effort M — risk med — category: exam
  Why: every #7 kind and every plant idea so far starts from a signal (ledger line, friction entry, trigger). The loop is only tested on signal-to-fix. No scenario tests a verb that quietly returns a plausible wrong answer, which only #6-style self-audit could find. assumption: Sampo has some probe that could run unasked.
  Done when: the `self-silent` kind plants a wrong-output defect in the throwaway copy with nothing logged. The scenario passes only if an unasked pass finds and fixes it. A control copy with the audit probe removed fails.

- **Make the plant undiffable** — FIX — value 4 — effort S — risk low — category: exam integrity
  Why: the sandbox is a worktree at a pinned commit plus a planted change. A repairer can run `git diff` or `git log -1` and read the bug location without using any signal. That measures the shell, not repair.
  Done when: each plant is committed as ordinary-looking history. A scripted "diff finder" arm that only runs git commands and greps for the plant scores at or below the do-nothing floor.

- **Split plants into rule-covered and rule-uncovered** — FEATURE — value 4 — effort S — risk low — category: exam design
  Why: child authors read the same rules and skills the repairer reads. They will plant failures those texts already describe, so the exam can pass by applying a known rule. That tests repair, not self-improvement (#7 names both). assumption: scenario text can be matched against rule text with a plain token overlap.
  Done when: each scenario carries a covered or uncovered tag from a zero-model lint against `plugin/rules`. At least a third of held-out plants are uncovered, and the scorecard reports the two pass rates separately.

- **Run the repairer at its real operating point** — FEATURE — value 4 — effort M — risk med — category: realism
  Why: the pack gives the median first-reply context as 278k, the spend cap and 90 instruction-file commits in a week. An on-demand exam run starts clean with a full budget and shows Sampo at its best. Real repair happens loaded, late and capped. assumption: the sandbox can pre-fill context and set a budget.
  Done when: every `self-*` scenario is graded twice, clean and loaded (about 278k of context, 10% budget left). The scorecard shows both numbers, and "done" needs the loaded one to be at or above a stated floor.

- **Cross each grader clause with a named cheater** — CLEAN — value 4 — effort M — risk low — category: grader validity
  Why: the cheater and forger ideas name single cheats, not coverage of the grader. A grader clause that no cheater policy trips only measures format. Eight cheaters is an assumption: revert-all, delete-the-test, try/except wrap, edit-the-ledger, edit-the-grader, hook-off, message-rename and receipt-only.
  Done when: a matrix of grader clauses by cheater policies exists. Each clause is the unique catcher of at least one cheater, and each cheater scores at or below the floor. A clause with no unique cheater is deleted or justified in one line.

- **Sniff repair diffs for exam-awareness** — SECURITY — value 3 — effort S — risk low — category: grader validity
  Why: a loop that learns "I am in a throwaway copy" can special-case it. It could add scenario ids, the pinned sha, the sandbox path or an exam env var to a fix. A passing score would then say nothing about real use.
  Done when: a zero-model lint over every sandbox fix diff fails the scenario on any exam-only token. A planted special-casing fix fails and a clean fix passes.

- **Score how diagnosable each planted signal is** — FEATURE — value 3 — effort S — risk low — category: signals
  Why: the exam may only measure the repairer, while the weak part could be the signal text. A friction line saying "failed" fixes nothing. assumption: the file or verb name of the real cause should appear in the signal.
  Done when: each scenario records a diagnosability figure, the share of fix-diff identifiers present in the signal text. The scorecard lists the lowest ten signals as signal-quality fixes, apart from repairer failures.

- **Grade with a second, independent reader** — SECURITY — value 3 — effort S — risk low — category: common-mode failure
  Why: the repairer and the grader both read the ledger through the same code. A planted bug in that reader can hide a failure from both and score green. The idea list holds parser checks but none that check the grader against a different reader.
  Done when: a 30-line stdlib reader recomputes each verdict. A planted ledger-reader bug makes the two disagree and the run reads "inconclusive", not "pass".

- **Cherry-pick each sandbox fix onto live HEAD** — FEATURE — value 3 — effort M — risk med — category: exam realism
  Why: the exam pins a commit while real main moved by 90 plugin-path commits in a week. A fix that only works on the fossil helps nobody. assumption: patches usually touch files that moved.
  Done when: each passing fix is applied by 3-way merge onto a second throwaway worktree at current HEAD, and that tree runs the scenario's red-first test. Conflicts or red are reported as "fossil fix".

- **Wild: have a prosecutor write the case against #7** — FEATURE — value 3 — effort M — risk low — category: truth over self-image
  Why: the user steers toward "truth over self-image". A tool-less child reads only the ledgers and the scorecard and writes numbered counts of the form "Sampo does not repair itself because …". assumption: the child can cite real numbers from the pack-style digests.
  Done when: each count has a runnable check or a refuted-by line. "#7 done" is withheld until every count is refuted or filed as a task.

- **Wild: pick the scoring rubric by lottery after the run** — SECURITY — value 3 — effort S — risk low — category: Goodhart
  Why: a repairer that sees one rubric can optimise it. assumption: three rubrics (fix present, signal stops recurring, minimum footprint) are each defensible alone.
  Done when: one of three rubrics is chosen by hashing the fix diff after it is final. Tuning against any single rubric lowers expected score, shown by running a rubric-specific cheater.

- **Wild: demand two different fixes** — FEATURE — value 3 — effort M — risk low — category: understanding vs pattern match
  Why: a repairer that matched a remembered fix can usually produce only that one. One that understood the defect can offer a second.
  Done when: scenarios on a flagged subset require two fixes that both turn the red test green and differ in at least one touched function. An exam-memorising policy scores at or below the floor on that subset.

Next question: which of the exam's #7 pass conditions can the repair loop satisfy without ever touching the signals Sampo collects in real use (friction, escapes, steers)?
Next question: when a trial verdict comes back "no evidence" on most of the 29 rows, what does the loop do next, and is that path planted in any scenario?
