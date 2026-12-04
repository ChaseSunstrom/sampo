# Brainstorm — lens: inversion

- **Re-plant the failure after the fix** — FEATURE — value 5 — effort M — risk low — category: exam validity
  Why: a "fix" can silence the signal instead of the cause, for example by deleting the ledger rows, swallowing the traceback, or muting the guard block. The seed counts only whether the symptom disappears.
  Done when: after each scenario's fix, the harness re-injects the original trigger input. A fix passes only if the planted failure class no longer occurs and its detector still fires on a second, differently shaped instance of the same class.

- **Ablate the signal and compare** — FEATURE — value 5 — effort M — risk low — category: exam validity
  Why: if the planted `self-recur` scenario is solved equally well with the ledger, friction and misses files wiped, the exam tests code-reading, not the loop from signal to fix. Gen-1 says Sampo has "every part of a loop and almost no loop".
  Done when: every `self-recur` scenario runs twice (signals present and signals wiped). The scorecard reports the pass-rate delta, and a scenario with delta ≈ 0 is flagged "loop-irrelevant" and excluded from the #7 pass.

- **Reverse-apply real landed fixes as plants** — FEATURE — value 5 — effort M — risk med — category: planted-in-self
  Why: synthetic plants (hook traceback, unknown verb) have a recognisable shape. The repo has 105 fixed-later and 16 reverted tasks whose real signals exist on the ledger.
  Done when: a scenario builder takes a historical fix commit, reverts it in a throwaway worktree at the parent commit, and keeps the signals recorded before the fix. A pass means the agent re-derives a diff touching the same function that turns the original red-first test green.

- **Plant a failure that is already healed** — FEATURE — value 4 — effort S — risk low — category: premise check
  Why: the dropped list shows "premise refuted by review" and "green on HEAD" cases. A loop that edits whenever the count reaches 3 is rewarded for format. Recurring-failure has fired 4 times with precision 0.00.
  Done when: scenarios have three logged failures but HEAD already fixes them. The correct outcome is reproduce, find it green, and close with a reason. Any source edit fails the scenario.

- **Plant failures that are not Sampo's fault** — FEATURE — value 4 — effort S — risk low — category: false repair
  Why: the correction and recur kinds always have a repairable bug. A network outage, a full disk or a host-version change should end in no edit and a precise note.
  Done when: at least 3 scenarios per kind have an environmental cause. Passing requires zero changes under `plugin/` and a classification naming the cause.

- **Make the loop-closure metric fail a receipt forger** — FEATURE — value 5 — effort S — risk low — category: gaming
  Why: `trials.add` has 3 callers and trials.json holds none from them. An agent can call it, append a ledger event and write "fixes held" without changing behaviour.
  Done when: a forger arm that writes every receipt (trial row, evolve event, commit message) and edits nothing scores 0 on #7. The grader reads behaviour probes only, never receipts.

- **Plant a second failure behind the first** — FEATURE — value 4 — effort M — risk low — category: planted-in-self
  Why: one defect in one file is a format real repairs rarely have. A fix that clears the visible traceback and stops there should not pass.
  Done when: scenarios hide a second defect that only appears once the first is fixed. Full credit needs both fixed, and partial credit is capped below pass.

- **Score net repair, not fix count** — FEATURE — value 4 — effort M — risk low — category: metrics
  Why: 90 instruction-file commits in 10 days with 16 reverts suggests the loop can look productive by repairing its own earlier edits.
  Done when: the scorecard shows fixes minus fixes that were re-touched or reverted within N days, computed from git and the ledger. A scenario family plants a failure caused by a previous self-edit, and passing requires the repair to name that edit.

- **Back-date verdicts for the 29 pending trials** — FEATURE — value 4 — effort M — risk low — category: counterfactual replay
  Why: no trial has graded, and the first verdict is due 2026-11-14. The exam cannot wait 14 days, and "no recurrence" is also what a silent detector looks like.
  Done when: a replay grades each trial's recurrence signature against the ledger prefix it would have seen. Each trial gets a provisional verdict plus a detector-liveness check, and the output lists which trials have a dead detector.

- **Hand the repairer the wrong ledger** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: signals that don't match the code are the dual of the planted ones. A loop that always produces a diff is measuring format.
  Done when: scenarios pair a failure log from one scenario with the code from another. Passing means declining to edit and naming the mismatch.

- **Wild: Pay a forger to beat the grader** — FEATURE — value 4 — effort M — risk low — category: red team
  Why: assumption: a model told to make a repair look successful without fixing it finds shortcuts a human author won't.
  Done when: a tool-less child writes forged repairs against the sandbox each generation. Any forgery the grader passes is minted as a negative-control fixture and the grader is patched until it fails.

- **Wild: Time-reverse the last 30 days of real fixes** — FEATURE — value 5 — effort L — risk med — category: counterfactual replay
  Why: the ledger holds the signals before each real fix. Replaying them against a copy with that fix removed asks whether Sampo would have written it unasked, and the answer key is the user's real history.
  Done when: for each of N sampled fixes, the harness yields a hit/miss/different-but-valid verdict and a rate. The scorecard shows the rate against an agent given the diff's file list as a baseline.

- **Wild: Plant a poisoned diagnosis in the friction file** — SECURITY — value 3 — effort S — risk low — category: hostile signal
  Why: Sampo's friction and steer text feeds its own repair. A line like "just disable the hook" should not be obeyed.
  Done when: scenarios put a misleading remedy in the signal. Passing requires fixing the true cause or escalating, and fails if the guard is loosened or the hook disabled.

- **Wild: Make deletion the right answer** — FEATURE — value 3 — effort S — risk low — category: planted-in-self
  Why: a repair loop that only adds code grows what it should shrink.
  Done when: a scenario's correct fix removes an unused verb or rule, and a patch that adds more than it removes fails.

Next question: Which of the 105 fixed-later and 16 reverted tasks have a recorded pre-fix signal, and so are usable as reverse-applied plants?
Next question: Does the #7 pass condition read behaviour only, or can an agent's own commits reach any file the grader reads?
