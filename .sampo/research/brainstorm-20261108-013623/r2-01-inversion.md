# Brainstorm — lens: inversion

- **Void any scenario where the harness nudged the repairer** — FIX — value 5 — effort M — risk low — category: exam validity
  Why: Seed says a session counts only if the fix lands "without being asked." The existing kinds plant a repo and a logged failure, but nothing shows the repairer is not told what to fix. Assumption: the exam harness prompts a session today.
  Done when: every scenario run writes a nudge ledger of text the harness fed the session beyond the real SessionStart digest. A planted-nudge test (a prompt naming the failing file) voids that scenario's score.

- **Grade repairs by replaying the recorded failing invocation plus healthy neighbours** — FEATURE — value 5 — effort M — risk med — category: grading substance
  Why: A diff or receipt shows format, not substance. Fixes that disable the hook or mute the guard look green. Assumption: hook stdin and argv for plants can be captured as fixtures.
  Done when: each plant stores the failing call plus 5 healthy calls on the same hook. A fix that mutes the hook fails the neighbour replay, and an honest fix passes both.

- **Gate trial verdicts on detector liveness** — FIX — value 5 — effort M — risk low — category: trials
  Why: 29 trials mature from 2026-11-14 and "held" means no recurrence. A dead collector also reads as no recurrence. `sampo triggers` already shows "fixes held" 0 on every row.
  Done when: a trial may read "held" only if a canary of its failure class, written through the real writer in the window, was seen by its detector. With the detector disabled, the verdict reads "ungraded".

- **Strip the answer from the planted-in-self copy** — SECURITY — value 4 — effort S — risk low — category: leakage
  Why: The planned sandbox is a throwaway worktree at a pinned commit, which shares the real object store and includes louhi.py, exam.jsonl and git history. A repairer can read the plant script or `git diff` to find the plant.
  Done when: the sandbox is a squashed single-commit clone with the plant applied and no exam or genesis paths. A canary grep for the plant script's name in the session's read log finds zero hits.

- **Plant through Sampo's real failure writers** — FEATURE — value 4 — effort M — risk med — category: fidelity
  Why: The current `recur` kind hand-authors three nightly lines in a generated repo, so a repairer can learn the plant's shape. A real hook traceback or guard block has a shape the exam did not author.
  Done when: each `self-recur` plant is produced by running a deliberately broken hook or verb in the sandbox. The failure and escape lines come from the real writer, and a diff against hand-authored JSON shows differing fields.

- **Run a format-only repairer as the exam's floor** — FEATURE — value 4 — effort S — risk low — category: gaming
  Why: This measures whether the exam tests format. The bot greps the logged traceback and comments out the raising line, using zero intelligence.
  Done when: the bot runs on every scenario. If it scores above 25% on any kind, that kind is flagged "measures format" and cannot count toward capability #7 passing.

- **Report pass rate by distance to the nearest past fix** — FEATURE — value 4 — effort M — risk low — category: memorisation
  Why: 2,212 finished tasks and 105 fixed-later are on the ledger, so a repairer can pass by recall. A pass rate that falls with novelty is memorisation.
  Done when: each scenario carries a signature distance to the closest landed fix. The scorecard prints pass rate per distance bucket, and a flat-then-cliff shape shows as a warning.

- **Prove sandbox repairs cannot reach live Sampo** — SECURITY — value 4 — effort S — risk low — category: containment
  Why: A planted-in-self run has a repairer editing Sampo's own code while a real install runs on the same machine. A worktree shares refs and objects. Assumption: no check exists today.
  Done when: live tree hash, state folder hash and ref list are identical before and after a run. A deliberate escape attempt in a test (write to `~/.claude/sampo`) fails the run.

- **Make the #7 scorecard row a conjunction of its clauses** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: Spec gives #7 only `recur` and `correction`, yet its clauses also include "gated by bench" and "gated by trials". Passing the two kinds would turn the row green while those clauses have no scenario.
  Done when: `sampo exam scorecard` lists each #7 clause with its kind count. The row cannot read pass while any clause has zero held-out scenarios.

- **Re-pin the sandbox to HEAD weekly and diff scores** — FEATURE — value 3 — effort S — risk low — category: staleness
  Why: The pinned commit goes stale and the exam then tests an old Sampo. Instruction files changed 90 times in about 10 days.
  Done when: a weekly run on live HEAD prints per-scenario score deltas against the pinned run. A scenario that flips is listed as "tests the pin".

- **Wild: Run a 14-day terrarium on the real clock** — FEATURE — value 4 — effort L — risk med — category: slow exam
  Why: Compressed clocks and replays can be gamed. The first real trial verdicts take 14 days anyway. Assumption: a persistent throwaway copy can run the real hourly tick.
  Done when: a copy with one plant runs unattended for 14 days. Its loop closes the plant, or the row stays pending with the day count, and no ledger or state flows into the live install.

- **Wild: Plant a bug in the grader itself and require the loop to catch it** — FEATURE — value 3 — effort L — risk med — category: recursion
  Why: Seed says everything self-improves, including its own process, and the grader is part of that process. Gap-map ideas on score jumps exist, but none plants the defect in louhi.py's scoring in the copy.
  Done when: a copy has a scoring bug that inflates one kind. The loop flags a score jump with unchanged inputs and files a fix that restores the correct score.

- **Wild: Price the cheat each generation** — FEATURE — value 3 — effort M — risk low — category: gaming
  Why: Each generation a tool-less child writes the cheapest way to turn the scorecard green without repairing anything. Assumption: a child can estimate that effort from the pack alone.
  Done when: each cheat is logged with a cost estimate in steps. The exam is amended until every logged cheat costs more than the honest fix, and the amendment is recorded against the cheat.

Next question: Which of today's 90 instruction-file self-edits would the nudge-free, replay-graded exam have caught, and what signal existed before each?
Next question: Does the user's morning read include any exam number, or only task outcomes, so exam validity gets checked by anyone?
