# Brainstorm — lens: blind spots

The blind-spot asks in the pack fall into five classes. For each, the question a brainstorm should have asked, and what is still missing, is below.

1. **Skills and verbs for hand work (T-3857, 3859, 3867).** Question: "Which routines does a session repeat by hand with no verb?"
2. **Sampo's own lifecycle (T-3874 and parts).** Question: "How does a merge reach every place Sampo runs?"
3. **Running code staler than main** (live page server, parlor's session, GitHub ship lag). Question: "Which consumers hold a copy of Sampo?"
4. **Bookkeeping that disagrees with git** (22 "unmerged" lanes). Question: "Which ledger has no reconciler?"
5. **Gates that pass on nothing** (`task prove` with 0 test files). Question: "Which gate can be green having examined zero things?"

I looked for ideas the "so far" list doesn't already hold. Some of them extend ideas already listed, and say so.

- **Lint every state for a driver** — CLEAN — value 4 — effort S — risk low — category: liveness
  Why: after T-3841 every tower waits on a session step that nothing drove, and the user had to ask for T-3843. Existing ideas probe liveness at run time. This is a static check.
  Done when: `sampo doctor` lists every persisted state in towers, tasks, lanes and holds with the driver that leaves it, and a test adds a state with no driver and sees the lint fail.

- **Keep a registry of every place Sampo code is copied** — FEATURE — value 5 — effort M — risk med — category: update
  Why: the live page server, the plugin cache, parlor's session and the renamed plugin were all stale after merges. Each was a separate hand fix. Assumption: the copy sites are enumerable (installed bin, plugin cache, shims, systemd units, live page, the mod).
  Done when: `sampo update` walks one registry, refreshes or flags each consumer, and a test that adds an unregistered copy site fails.

- **Write a merge receipt listing every post-merge obligation** — FEATURE — value 4 — effort M — risk low — category: ship
  Why: GitHub got no code from 13:16 to 23:5x because priority trains never shipped, and merged lanes stayed open after hand closes. The obligations are close, ship, service restart, cache refresh and site data.
  Done when: each merge row shows done or pending per obligation, and a merge through a priority train shows "ship: pending" within one tick.

- **Quiesce before an automatic update** — FEATURE — value 4 — effort S — risk med — category: update
  Why: T-3874 part 2 updates from SessionStart or the idle tick while lanes, trains or a Kalevala round may be mid-flight. Assumption: nothing serializes them today.
  Done when: the update takes a maintenance lock, waits for no land or train in progress, and a test with a train holding the lock defers the update and logs why.

- **Make "examined zero" never green** — CLEAN — value 4 — effort M — risk low — category: gates
  Why: `task prove` in a lane reported "0 test file(s)" and passed (T-3841, T-3842). This generalizes the existing single-gate fixes into one contract.
  Done when: every gate prints "examined N", N=0 exits non-green with a named reason, and a test enumerates every gate verb.

- **Lint skills against the live verbs** — CLEAN — value 3 — effort S — risk low — category: skills
  Why: 3857, 3858 and 3859 grow many skills and playbooks that name verbs. The folder and verb renames in the pack already show names drifting. Assumption: skills cite verbs by literal name.
  Done when: a skill naming a verb or flag that `sampo --help` doesn't list fails `sampo check`, and the lint runs in the ship gate.

- **Journal macros so a half-run resumes** — FEATURE — value 4 — effort M — risk med — category: calling cards
  Why: T-3867 macros replace many tool calls, such as a hand-close. A macro killed midway would leave a half-closed task. Existing journaling covers Kalevala steps, not macros.
  Done when: a macro killed after step 2 reruns from step 3 and prints the resume command, and a test kills it at each step.

- **Add update channels and a hold** — FEATURE — value 3 — effort S — risk low — category: update
  Why: T-3874 gives one off switch for a default-on update. Assumption: a user wants "not this week" or "skip this version" rather than off. This follows the "rollback" and "pin" ideas.
  Done when: `sampo update --hold 7d` and `--skip <ver>` persist, and the auto check honors them.

- **Name the update endpoint on first run** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the standing rule is "nothing sent without an explicit setting", and auto-update is a new default-on outbound fetch.
  Done when: the first run prints the one remote it will contact and how to disable, and a test finds no other host contacted by the check.

- **Give every installer "needs you" line a fix and a re-check** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: T-3883 adds `!` lines to the summary. A line that names no action is a dead end.
  Done when: each `!` line prints a copy-paste command, and `sampo doctor` flips it to ✓ after the fix.

- **Declare ledger invariants and let the hourly tick check them** — FEATURE — value 4 — effort M — risk low — category: bookkeeping
  Why: the builder cap and UNMERGED_MAX counted merged-but-open lanes, which refused builders. A reconciler per ledger doesn't exist as one mechanism.
  Done when: one file lists invariants as pure queries (lanes vs git, ship marker vs remote, holds vs the queue), a violation files a task, and a planted violation is caught within one tick.

- **Wild: eat the release build every Friday** — FEATURE — value 3 — effort M — risk med — category: dogfood
  Why: assumption: Sampo's author runs a dev checkout, which `sampo update` refuses, so the release path that strangers use is exercised least.
  Done when: one session a week runs from an install that tracks the release branch and updates through the real auto-update, and the update, migration or breakage is logged.

- **Wild: score the asks the tool predicts for its user** — FEATURE — value 3 — effort M — risk low — category: forecasting
  Why: the pack's list of asks nobody predicted is the evidence. Each morning a child writes the three asks the user is likeliest to make, sealed with the date, and real asks are matched to them.
  Done when: a hit-rate over 30 days appears in `sampo scorecard`, and misses file their class.

- **Wild: fuzz the tick with every possible state value** — SECURITY — value 3 — effort M — risk low — category: liveness
  Why: this is the dynamic twin of the driver lint. It writes each state value into a copy of the state tree and runs one tick.
  Done when: a state value that leaves a record unchanged and unreported is listed as a ghost, and a planted ghost is found.

Next question: Which of Sampo's persisted state values or switches can only be set by a path the user cannot see or reverse?
Next question: When the user touches the product by hand (a restart, a hand close, a cache clear), what does Sampo record about why it was needed?
