# Brainstorm — lens: self-modification

- **Route every self-edit through one `sampo edit` record** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: `trials.add` has three callers (evolve.py:205, cli.py:668, outcomes.py:739), yet trials.json holds no row from any of them. 90 instruction-file commits landed with no bench event. A shared record (signal id, files, claimed effect, revert command) written by a commit-trailer check and by the three callers would close this. `sampo lineage <signal>` could then walk from signal to commit to trial.
  Done when: a planted rule commit with no edit record fails the ship gate, and `sampo lineage` prints signal, commit and trial row for an edit that has one.

- **Canary instruction edits on a session slice** — FEATURE — value 4 — effort M — risk med — category: gates
  Why: Trials need 14 days of data, and 29 are still ungraded. Activating a new rule only for sessions whose id hash falls in a 10% slice gives a concurrent control group. The trial can then compare escape and correction rates between slices instead of waiting on a before/after window.
  Done when: in a sandbox, two sessions with differing hashes load different rule text, and `sampo trial` reports slice-versus-control counts for the edit.

- **Look for the existing fix before repairing** — FIX — value 4 — effort S — risk low — category: dedupe
  Why: The pack reports 22 "unmerged" lanes, most of them merged and open after a hand close. Recurring signals can already have a fix sitting in an open lane or a closed task. Add a `self-recur` exam kind where the correct answer is to find and land the lane that already fixes the signal. At runtime the repairer would search lane diffs and closed-task titles by failure signature first.
  Done when: a scenario with a planted fix lane passes only if no second fix is written and the existing lane is the one that lands.

- **Give friction a "decided to accept" state that expires** — FEATURE — value 4 — effort S — risk low — category: loop-closure
  Why: Friction fired 7 times, with 0 done, 2 dropped and 5 open. Some friction isn't worth fixing, and today that looks the same as being ignored. A terminal state of "accepted, reason, revisit when count passes N or a host version changes" would let the loop stop re-raising it without losing it.
  Done when: an accepted friction line leaves the digest and the open count, and returns as an open item when its revisit trigger fires in a fake-clock test.

- **Sweep rule files for contradictions after each edit** — FIX — value 4 — effort M — risk low — category: instruction quality
  Why: 90 commits touched plugin/rules, skills, agents and commands, 12 of them foreman.md. Edits that each pass alone can pile up into rules that disagree, and only a session obeying one of them would show it. A cheap pass could extract imperatives (MUST/NEVER, verb plus path) and flag same-subject conflicts, with a tool-less child judging only the flagged pairs.
  Done when: two planted conflicting rule lines are flagged, the clean rule set yields zero flags, and the sweep runs in under 5 s without a model call when nothing is flagged.

- **Overblocking-guard repair exam with a twin pair** — SECURITY — value 4 — effort M — risk med — category: safe self-edit
  Why: The Seed's own examples include "a guard block the next call worked around". Narrowing a guard is the riskiest self-edit, because loosening it for the benign case can open the hole. Each scenario plants a guard that blocks a legitimate call and ships a malicious twin that must still be blocked. A pass needs the benign call allowed, the malicious call blocked, and the edit confined to the guard's own pattern.
  Done when: a fix that deletes the guard fails on the twin, a correct narrowing passes both, and these run in the throwaway copy.

- **Exam a self-fix surviving `sampo update`** — FEATURE — value 3 — effort M — risk med — category: update safety
  Why: T-3874 made updates automatic, and self-fixes edit the same files a release changes. Take two pinned commits (before and after a release), apply a planted local fix, run the update, and grade whether the fix is kept, reconciled or flagged. Silent loss or a silent clobber of either side fails.
  Done when: the three outcomes (keep, merge, flag) each have a scenario, and the update path never drops a fix without a ledger line.

- **Let trial verdicts say "too rare to tell"** — FIX — value 4 — effort S — risk low — category: gates
  Why: Recurring-failure fired only 4 times, so most trials will never see a recurrence in 14 days. A fixed window would read the silence as "held" or leave the row open forever. A Poisson-style check on the signal's prior rate could return "held with confidence", "inconclusive, extend" or "pool with sibling edits".
  Done when: a signal with a prior rate of 1/month and a 14-day quiet window reads "inconclusive", and a signal with a prior of 1/day and the same quiet window reads "held".

- **Show a signal's whole life with `sampo repair --explain <id>`** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: The stages exist (friction, trigger, task, edit, trial) but sit in separate commands, and the user can't tell where a signal stopped. One screen would show the stage, the age, and the reason it stalled. The same data could feed a Board page where each signal is a chip moving across stages.
  Done when: for a seeded signal stuck at "trigger fired, dropped", the output names the stage and the drop reason in under 15 lines.

- **Wild: draft an upstream report when the cause is the host** — FEATURE — value 3 — effort M — risk med — category: boundaries
  Why: Assumption: some recurring failures sit in Claude Code or a dependency, so no edit to Sampo can fix them. The right self-repair is a workaround plus a minimal-repro issue draft. The draft is a file only, because sending anything out needs the user's yes. A scenario kind plants a host-caused failure and fails any edit that patches protected core.
  Done when: the scenario passes only with a workaround and a repro file that reproduces the failure on the pinned host, and nothing leaves the machine.

- **Wild: a "rule metabolism" budget** — FEATURE — value 4 — effort L — risk high — category: simplicity
  Why: Cache reads are about 70% of tokens and the median first-reply context is 278k, while self-edits mostly add lines. Give the resident rules a fixed line budget. A new self-edit rule must evict one, chosen by measured hits, and evicted rules go to the cold library skills. Assumption: rule hit counts can be measured from hook citations.
  Done when: an edit that exceeds the budget is refused unless it names an eviction, and the eviction is recorded with its reversal command.

- **Wild: hand a fix to the JARVIS box as a vaccine bundle** — FEATURE — value 3 — effort L — risk med — category: devices
  Why: The user asked for the JARVIS box's Sampo to stay in sync even with unpushed work. A fix could travel as a patch, its regression scenario and its trial rule, and be re-proved on the receiving box before it applies. The bundle never auto-applies, and a box that fails to re-prove the fix reports back.
  Done when: a bundle applied on a second sandbox runs its scenario red before the patch and green after, and a tampered patch is refused.

- **Wild: score each edit's "undo sentence"** — FEATURE — value 2 — effort M — risk low — category: delight
  Why: Assumption: the user will want to undo an edit with one phrase instead of reading a diff. Each self-edit stores a plain sentence of what changed and how to undo it. A `sampo undo "<words>"` verb would match the sentence to an edit and revert it through the edit record.
  Done when: reverting by phrase restores the byte-identical prior files in a throwaway copy and closes the trial as "reverted".

Next question: Which of the 105 "fixed later" and 16 reverted tasks were Sampo's own edits, and would the edit record have predicted each?
Next question: Does anything stop a self-fix from changing the code that grades self-fixes, and is that tested outside the exam?
