# Brainstorm — lens: simplicity

- **Cluster the idea catalogue before every brainstorm** — CLEAN — value 5 — effort M — risk low — category: brainstorm hygiene
  Why: this pack carries roughly 3,000 "ideas so far" lines, and the same mechanism recurs in a dozen phrasings (marginal-yield stop, kill reason plus probe, fake-alternative check, ledger). The pack is mostly repetition, so lenses burn their budget reading it.
  Done when: `sampo ideas clusters` prints at most 15 named mechanisms with member counts, and the brainstorm pack lists clusters instead of raw lines, at least 70% smaller.

- **Define "done" as one file of runnable checks** — FEATURE — value 5 — effort M — risk med — category: goal to finish
  Why: aspect #4 says the plan must know when it's "actually done rather than merely stopped". Today that is spread across a DONE-WHEN, sweeps and exam lines. A single `finish.md` per goal has one check command per line, and done means every check exits 0.
  Done when: `sampo goal done <goal>` exits 0 only if every check passes. A goal with a failing check can't be marked done, and a stopped run reports "stopped, not done".

- **Make Kalevala's next step a pure function of files** — FEATURE — value 5 — effort M — risk med — category: kalevala
  Why: the user's own ask is that Kalevala climbs unattended, because after T-3841 every tower waits on a session step nothing drives. If `next_step(tower_dir)` returns a step or "done" from files alone, a crash or compaction needs no stored cursor.
  Done when: killing the driver with SIGKILL mid-step and restarting it resumes the same step, with no state outside the tower directory.

- **Collapse install.sh into a thin call to `sampo update`** — CLEAN — value 4 — effort S — risk low — category: install/update
  Why: T-3874 part 3 asks for install.sh to be cleaned up (steps numbered twice, "two are labelled 6") while parts 1 and 2 build the same fetch/verify/migrate logic in Python. Two implementations of one job will drift.
  Done when: install.sh is under 40 lines, does no migration itself, and a fresh install and an update run the same code path (checked by a test that diffs the call traces).

- **Sweep the deferred pile into an expiring archive** — CLEAN — value 4 — effort S — risk low — category: queue
  Why: open work lists about 25 "Later from T-07xx/T-08xx" items, deferred since long ago, plus several blocked ones. The standing rule forbids killing ideas for ambition, so archive each with its re-open trigger instead of deleting it.
  Done when: `sampo prune` moves deferred items untouched for 60 days into one `archive/deferred.md` with a trigger line each, the open list drops below 30, and no item is lost.

- **Keep one alias table for the Foreman→Sampo rename** — CLEAN — value 4 — effort M — risk med — category: rename
  Why: the rename touches shims, plugin ids, folders (mods/foreman-ui, ~/.claude/foreman), Ward patterns, SAMPO_* env vars and docs, and "every old name keeps working" is a standing rule. One `names.json` read by all of them stops the lists from diverging.
  Done when: grep finds no hard-coded old/new pair outside `names.json`, and a test fails if the Ward refuses a name under one spelling and not the other.

- **Cap every plan at one screen** — FEATURE — value 4 — effort S — risk low — category: planning
  Why: assumption: a plan the user can't read at a glance gets ignored, and the user keeps reopening broad asks. The goal-to-finish output would be at most 12 ordered items, each with an effort letter and a check, and anything more becomes "later".
  Done when: the plan renderer refuses more than 12 top-level items and spills the rest into a sub-plan file.

- **Give depth two levels, keyed on reversibility** — CLEAN — value 4 — effort M — risk med — category: thinking depth
  Why: the ideas list proposes depth knobs per tier, per model, per area and per knee, which is a lot of surface. Answering the "should depth differ per model" question: start with the one cheap, observable axis (can this be undone with `git revert`?) and add axes only when a replayed case shows a miss.
  Done when: one function returns `shallow` or `full` from the diff footprint, and replaying closed FIX tasks shows no more reopens than the current three-tier scheme.

- **Merge the cold-read ladders into one `sampo review` verb** — CLEAN — value 3 — effort M — risk med — category: review
  Why: assumption: Haiku-then-Sonnet reads, drift checks, completeness sweeps and cross-cutting reviews each have their own entry point (steers 2026-10-30 and 11-01). The user asked to keep the rules but not the sprawl.
  Done when: one verb runs all of them in the standing order and prints a single pass/fail with quoted lines, and the old verbs call it.

- **Wild: Deletion Day** — FEATURE — value 3 — effort M — risk med — category: self-improvement
  Why: wild. One run a week where Kalevala may only delete code, rules and context, and the exam must stay green. The lean steer says growth without measurement waits; this is its mirror.
  Done when: a run ends with a net negative line count, an unchanged exam score, and a list of what was removed with a revert key.

- **Wild: Brainstorm bankruptcy** — FEATURE — value 4 — effort S — risk low — category: brainstorm hygiene
  Why: wild. Archive all prior ideas into one file and give the next brainstorm pack only the user's words, the open FIXes and the cluster names. Nothing is killed: the file is searchable, and a lens that wants to reopen an idea must cite it.
  Done when: the pack's "ideas so far" section is under 60 lines and a re-proposed archived idea is flagged as a duplicate by a zero-model check.

- **Wild: The one-page tower** — FEATURE — value 3 — effort M — risk low — category: observability
  Why: wild. `sampo tower` prints one page: generation, current step, the failing checks from `finish.md`, spend and the next action. Nothing else. A user returning after days reads that and decides whether to intervene.
  Done when: the output fits 40 lines at 80 columns for any tower and is generated from files only.

- **Wild: Goal in one sentence, plan on request** — FEATURE — value 4 — effort L — risk high — category: goal to finish
  Why: wild. The user types a sentence and gets back "I'll work toward X; done when A, B, C pass", with the long plan stored but not shown. Assumption: the user reads receipts, not plans.
  Done when: a vague one-line goal produces a three-line commitment and a stored `finish.md`, and `sampo goal show --full` prints the plan.

- **Stop adding verbs: require a session path or a deletion** — CLEAN — value 3 — effort S — risk low — category: surface area
  Why: the steer says every capability must be called by a real session path, and new verbs keep appearing (bisect --hunks, hotfn, prove --mutate). A ship gate that rejects a new verb with no caller, or pairs it with a deleted one, enforces that.
  Done when: the gate fails a branch that adds a verb with no session-path caller, and passes it once the caller or a removal is in the diff.

Next question: which of the existing verbs and rules have had zero real invocations in the last 60 days, and what would the user notice if they vanished?
Next question: if the user read only `finish.md` and the one-page tower for a week, would they still know whether the goal was actually done?
