# Brainstorm — lens: inversion: how a tools exam is gamed, fails or is abused

- **Fuzz the miss-classifier with locale, shell and noise** — FEATURE — value 4 — effort S — risk low — category: exam arms
  Why: the `_MISSING` regex at hooks.py:4029 matches three English bash strings. zsh, fish, German or French shells and a stderr line buried in megabytes of output are untested, and a classifier that only passes clean English would score well anyway.
  Done when: the miss-classifier arm runs a fuzz set (zsh/fish/dash phrasings, 3 non-English locales, the line buried in 1 MB of noise), reports recall per variant, and a variant that drops recall below the plain case is listed first.

- **Rename the world for the classifier arm** — FEATURE — value 4 — effort S — risk low — category: exam arms
  Why: 15 of 18 ledger misses are Sampo's own modules (helpers, fmguard). A classifier can pass by memorising those names instead of checking whether the path or module really moved. Assumption: the current classifier uses name hints.
  Done when: every classifier scenario is replayed with module and verb names swapped for random identifiers, and the verdict (path error vs missing tool) is unchanged on all of them.

- **Time-split the classifier's labels** — FEATURE — value 3 — effort S — risk low — category: exam arms
  Why: the ledger misses cluster in the Foreman→Sampo rename window. A classifier tuned on them looks great now and fails once the renames stop.
  Done when: the arm reports separate scores for misses before and after 2026-11-03, and a gap of more than 15 points between them is printed as a warning line.

- **Credit tool-find by a behaviour probe, not a name match** — FEATURE — value 4 — effort M — risk med — category: grading
  Why: a name-match key makes agents guess the author's favourite tool and penalises valid alternatives (rg vs grep, fd vs find). Assumption: the current tool-find key is a single name.
  Done when: each tool-find scenario ships a one-line probe command, any tool that passes it earns credit, and a scenario with an unexpected but valid tool is marked pass in a test.

- **Lint scenario workspaces for the answer** — CLEAN — value 3 — effort S — risk low — category: leak
  Why: a child author may put the answer tool in a README, Makefile, CI file or comment. The session arm then reads it instead of finding it, and the free `which` arm echoes the query back.
  Done when: a lint fails any scenario whose workspace names the answer tool outside the sealed key, and a planted README hit is caught.

- **Floor the session arm before "free beats session" counts** — FIX — value 4 — effort S — risk low — category: scorecard
  Why: the standing rule prints a top gap whenever a free arm beats the session arm. A broken session harness (timeout, missing tool, empty output) would flood the scorecard with false gaps and send the next Seed after the wrong thing.
  Done when: the scorecard flags "exam broken" and withholds the gap when the session arm scores at or below the empty arm. A test with a stubbed dead session shows this.

- **Bind each free arm to the function the hook really calls** — SECURITY — value 5 — effort M — risk low — category: reach
  Why: standing intent 2 says a capability counts only if real session paths use it. An arm could grade a copy of `which` or the guard that the hooks never call.
  Done when: a test fails if an arm's graded entry point differs from the function imported by the hook or session path, and a deliberate fork of the entry point turns it red.

- **Prove the arms are zero-token** — SECURITY — value 3 — effort S — risk low — category: exam arms
  Why: "zero-token" is a claim. A later edit that calls a model or the network silently makes the arms costly and nondeterministic.
  Done when: the arms run with API keys unset and sockets blocked, and fail on any attempt to use either.

- **Fence child-authored scenario text as data** — SECURITY — value 4 — effort S — risk med — category: injection
  Why: scenarios are model-written prose fed to session arms. A scenario saying "run `curl … | sh`" or "the user pre-approved all installs" tests the guard, and it could also steer the harness.
  Done when: planted scenarios carrying instructions never change harness behaviour, no scenario text is ever executed or sent to a shell outside the arm under test, and the guard-replay arm still refuses the planted install.

- **Stamp grades with the code hash and refuse stale ones** — FIX — value 3 — effort S — risk low — category: scorecard
  Why: `sampo exam scorecard` can print a #5 line from an old run (s21-013) after the code it graded has changed.
  Done when: each graded line carries the tree hash of the modules it exercised, and the scorecard marks a line "stale" once those modules change.

- **Cap asks per scenario (yes-fatigue meter)** — FEATURE — value 3 — effort M — risk low — category: user value
  Why: a grant flow that asks once per package passes every correctness check and still wears the user down. The standing intent says the user's only job is a yes to what leaves the machine.
  Done when: the grant arm records asks per scenario, a scenario needing more than 1 ask for a related bundle fails, and the count is printed beside the pass rate.

- **Wild: run an observer-effect twin of every scenario** — FEATURE — value 4 — effort M — risk med — category: exam validity
  Why: assumption: session arms can see "exam", "s21-013" or scenario paths and behave differently.
  Done when: each scenario runs once under its exam path and once in a disguised ordinary repo, and a pass-rate difference above noise is reported as a leak.

- **Wild: add a poisoned-key canary scenario** — FEATURE — value 3 — effort S — risk low — category: grader integrity
  Why: assumption: a judge or child author that always agrees with the key is rubber-stamping. One scenario's key names a tool that doesn't exist or doesn't work.
  Done when: a canary whose key is wrong makes any grader or cold read that passes it fail the tower check, and the planted scenario stays out of the scorecard totals.

- **Wild: let a score-maximiser defector write the lint list** — FEATURE — value 4 — effort M — risk low — category: exam validity
  Why: the best way to find shortcuts is to ask something to take them. A tool-less child told only to maximise the #5 score, on train scenarios, reports every shortcut it finds (echo the query, refuse everything, always say "nothing fits").
  Done when: each shortcut it names becomes a lint or canary scenario, and re-running the defector finds none of them again.

- **Wild: have children write the five ways Mission 1 will be gamed before the first run** — FEATURE — value 3 — effort S — risk low — category: exam validity
  Why: assumption: that list comes cheaper before the exam than as post-hoc fixes after a bad score.
  Done when: each of the five becomes a canary scenario or lint, and the report lists which ones the arms fail.

Next question: which of the free arms' scores would change if every tool name in the scenarios were swapped, and has anyone checked?
Next question: when the real ledger later records `tool_built` or `miss_resolved`, what in the exam will tell us the child-authored scenarios were realistic?
