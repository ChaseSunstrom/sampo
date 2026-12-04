# Brainstorm — lens: unspoken needs

- **Pin the planted copy against its own auto-update and tick** — FIX — value 5 — effort S — risk low — category: exam validity
  Why: T-3874 makes Sampo fetch and apply updates by itself, and the hourly tick and the JARVIS sync already run. A throwaway copy with its own tick could update itself to real HEAD and silently erase the plant. Assumption: the copy inherits those schedulers.
  Done when: an exam run in which the copy tries `sampo update` and its tick leaves the plant, the pinned commit and the live home byte-identical, and the scenario reports `isolated: true`.

- **Plant a silent failure and make the loop find it from an absent event** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: every signal Sampo repairs from (friction, failures file, escape, miss ledger) is something that got written. A hook that swallows its own exception and writes nothing leaves no signal. Assumption: some hooks fail open without logging. `capability_miss` is one that is meant to.
  Done when: each hook declares the ledger event it must emit, a planted swallowed error in the copy is flagged by an "expected event missing" check, and the loop files and lands the fix unasked.

- **Unify the five signal ledgers into one wound table with states** — CLEAN — value 4 — effort L — risk med — category: simplicity
  Why: the friction digest, failures file, `escape` events, miss ledger and steer trigger each have their own format and no shared lifecycle. The pack shows 184 escapes read by only two consumers. One schema (signal, class, state, fix, trial) gives the exam one thing to plant into and one thing to measure.
  Done when: `sampo wounds` lists all signal kinds with a state each, and a plant of any kind appears there and reaches `fixed` or `dropped` with a reason.

- **Reserve repair capacity in the builder cap and plant a starvation case** — FIX — value 4 — effort S — risk low — category: scheduling
  Why: the user's asks show the builder cap and UNMERGED_MAX refusing every builder for hours. A recurring failure queued behind feature work is the same shape. Assumption: repair tasks compete in the same queue as everything else.
  Done when: in a copy whose queue is full of feature tasks, a planted recurring failure is picked within N ticks, and a test fails if the repair reserve is set to 0.

- **Leave a crime-scene folder for every failed scenario** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: 0 of 13 capabilities pass and the user will have to work out why each one fails. Assumption: today a failed scenario's sandbox is torn down.
  Done when: a failed scenario keeps its worktree, state folder, transcript and diff. `sampo exam reopen <id>` prints the one command that re-enters it, and the folder is reaped after 7 days.

- **Show the cheapest unlock on every failing scorecard row** — FEATURE — value 4 — effort S — risk low — category: scorecard
  Why: #7 reads "too few (recur, correction)", which says what is missing but not what to do. Assumption: the user acts on the first concrete line they see.
  Done when: `sampo exam scorecard` shows, for each non-passing row, the one scenario or fix whose resolution would flip it, and the line names a real file or verb.

- **Grade the lesson and its check as a pair** — CLEAN — value 4 — effort M — risk low — category: loop discipline
  Why: standing intent (8) says every lesson becomes code, a rule plus an automatic check. 90 instruction-file commits landed with no evidence of either. Assumption: some of those added rules and no check.
  Done when: a repair that adds prose to `plugin/rules` without a test or hook fails the self-repair grade, and a repair that adds both passes.

- **Confess the weakest part, then plant exactly that (wild)** — FEATURE — value 4 — effort M — risk low — category: truth over self-image
  Why: principle 6 is "truth over self-image". Once a week a tool-less child reads only the commit log and the ledgers and writes "where Sampo is most likely to break". The exam plants those wounds, and the gap between what Sampo said and what failed becomes a calibration score.
  Done when: a weekly `confession.md` exists, each line maps to a planted scenario, and the scorecard shows the confession hit rate.

- **Draft upstream bug reports for failures that are the host's, not Sampo's (wild)** — FEATURE — value 3 — effort M — risk med — category: outward-facing
  Why: the steered note about Claude Code having no 5-hour window, and the stale-plugin-name sessions, show that some failures originate in the host. Self-repair currently has nowhere to send them. Sending a report needs a yes.
  Done when: a planted host-side fault produces a redacted local draft with a repro, queued as one yes item, and nothing leaves the machine without it.

- **Record a real planted repair as the README demo (wild)** — FEATURE — value 3 — effort S — risk low — category: docs, delight
  Why: the user asked for real screenshots and diagrams of the loop in the README. A terminal cast of a wound planted in a copy and fixed unasked is both demo and evidence.
  Done when: the README embeds a cast generated from an exam run, and a check fails if the cast no longer matches a passing scenario.

- **Hold a pretend-user week on the copy's clock (wild)** — FEATURE — value 3 — effort L — risk med — category: exam
  Why: the first trial verdict only falls due on 2026-11-14 because trials mature on a 14-day wall clock. A compressed fake clock plus scripted corrections would let the loop run a "week" in an hour. Assumption: the clock is injectable.
  Done when: one run advances 14 simulated days, produces trial verdicts, and the loop lands at least one fix without a prompt.

- **Separate "I couldn't repair" from "there was nothing to repair" in grading** — FIX — value 3 — effort S — risk low — category: grading honesty
  Why: the triggers show done 0 and dropped 4, and the pack does not say whether those 4 were bad signals or bad repairs. A grade that treats both as a fail would hide the difference.
  Done when: every scenario outcome carries one of `fixed`, `rightly-dropped`, `wrongly-dropped` or `gave-up`, and the scorecard counts them apart.

Next question: Which of Sampo's background processes (tick, auto-update, JARVIS sync, live server) would still run inside a throwaway copy, and which would act on the live home?
Next question: What does the user do within a day of seeing a red exam row today (file a task, ignore it, fix by hand), and does the scorecard make the first of those the easy path?
