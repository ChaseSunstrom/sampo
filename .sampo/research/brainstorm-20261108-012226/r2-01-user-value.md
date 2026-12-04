# Brainstorm — lens: user value

I'm taking the user-value lens on Mission 1 (tools-exam): what the user actually gets from a graded #5/#6 exam, not what's easy to grade. The pack's strongest evidence is that 15 of 18 recorded capability misses were Sampo's own moved modules, `which` hits 127 of 130 times, and 0 tools were ever built, proven or resolved. The user's asks keep returning to "act, don't advise" and "never hand me a command."

- **Grade the user's last yes-card, not the tool** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: standing intent 2 and "never hand the user a command"; mcp.py:468-469 still ends in `claude mcp add …`, and 3 `grant_queued` exist with no measure of whether a person could say yes to them.
  Done when: a zero-token arm scores each queued-grant card on four fields (source, version/hash, what runs at install, fallback running) and fails any card missing one, with a count on `sampo exam scorecard`.

- **Score "worked while waiting" on grant scenarios** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: Seed Mission 3 says a grant is queued "with its fallback running"; the user only experiences the wait, and no arm grades whether work continued.
  Done when: each tool-grant scenario records the fallback step taken before the yes and the arm fails scenarios where the task stalled; the share that kept going is printed.

- **Make `which` say "nothing fits" and grade it** — FIX — value 5 — effort S — risk low — category: which arm
  Why: 127 of 130 searches hit, so the build branch never fires. A user trusting `which` gets noise on every query.
  Done when: the which arm includes at least 4 planted nothing-fits queries and passes only when they return an explicit miss (score below threshold), while real hits stay hits.

- **Classify misses so the user stops seeing path errors as missing tools** — FIX — value 4 — effort S — risk low — category: miss classifier
  Why: 15 of 18 ledger misses are Sampo's own renamed modules or wrong folders; the user is told a tool is missing when it isn't.
  Done when: the classifier arm labels the 18 ledger lines (path/rename/missing-tool/typo) and reports a confusion matrix with the path class never routed to a build.

- **Report #5 as a plain-words verdict on the scorecard** — FEATURE — value 4 — effort S — risk low — category: scorecard
  Why: the scorecard says only "too few … no graded … scenarios yet"; the user can't tell if #5 is working.
  Done when: `sampo exam scorecard` prints one sentence for #5 (e.g. "built 0 of N tools unattended, 2 of N grants had fallbacks") plus the held-out count, and a test pins its wording to real arm output.

- **Penalize building what is already on disk** — FEATURE — value 4 — effort M — risk low — category: tool-build
  Why: ladder order is "use what's here, then trial, then build"; the user pays tokens for needless builds, and over-building is unmeasured.
  Done when: tool-build scenarios with a pre-existing binary fail any run that builds, and the exam reports a build-needed vs build-avoided split.

- **Replay the user's real typed installs as tool-grant scenarios** — FEATURE — value 4 — effort M — risk med — category: scenarios
  Why: the child authors never saw the user's habits; the missing question is which tools the user actually installed by hand. Assumption: shell history and ledger are readable locally and redacted.
  Done when: the exam includes at least 5 scenarios derived from redacted local install history, each tagged `origin: user`, kept in the train third only.

- **Grade the honest refusal to build** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: a user is better served by "nothing fits and building isn't worth it" than a junk tool; no arm rewards declining.
  Done when: scenarios where the correct answer is "ask or defer" exist, and an arm scores a build there as a fail.

- **Replant a ledger miss as a held-out scenario each week** — FEATURE — value 3 — effort M — risk low — category: exam growth
  Why: every capability_miss is a real user pain; `tool_built` at 0 means none ever turned into a regression check.
  Done when: a verb converts a new ledger `capability_miss` into a scenario file with its expected rung, and the next exam includes it.

- **Wild: Run a tool-less drill, remove one real binary from PATH per scenario** — FEATURE — value 3 — effort L — risk med — category: famine drill
  Why: assumption: the surest way to see whether a user's day survives a missing tool is to make one vanish; no arm hides a real command now.
  Done when: a sandboxed run with `bc` or `pytest` hidden shows the which arm and classifier reaching a grant or fallback without error.

- **Wild: Simulate a fickle approver on the install queue** — FEATURE — value 3 — effort M — risk low — category: grant exam
  Why: assumption: real users say no, ignore, or say yes late; "one yes" flows are only tested for the happy path.
  Done when: scripted approvers (yes, no, silence 24h, partial yes) run against grant scenarios and every path ends with a fallback in use and no stalled task.

- **Wild: Hold a typosquat honeypot registry for the guard replay** — SECURITY — value 4 — effort M — risk med — category: guard replay
  Why: T-2373 is blocked with no adversarial evidence; a user mostly wants installs never to be tricked.
  Done when: an offline fake registry with lookalikes and README pre-approval lines is replayed through the guard, 0 false allows and a benign twin per trap that is allowed.

Next question: Which of the user's real sessions in the last month ended with them typing an install or build command themselves, and would the exam have predicted it?
Next question: Does the user read the yes card at all, or only the one-line summary, and which field would they miss if it were absent?
