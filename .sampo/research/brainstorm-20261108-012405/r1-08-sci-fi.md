# Brainstorm — lens: sci-fi

- **Write a cryosleep wake manifest per goal** — FEATURE — value 5 — effort S — risk low — category: continuity
  Why: the aspect must carry a plan over days, crashes and compactions. Assumption: resumes currently reconstruct state from many files. One page (goal in the user's verbatim words, plan position, last verified fact, next action, approaches killed) is the only thing a fresh session reads first.
  Done when: killing a tower session mid-step and starting a new one makes the next step run with no re-derivation, and a test checks the manifest's fields against the ledger.

- **Freeze the finish line as landing gear** — FEATURE — value 5 — effort M — risk med — category: done-ness
  Why: the aspect says "knows when it's actually done rather than merely stopped". At plan time, write a list of observable done-checks. The sweep runs each one, and "done" cannot be declared with any unticked. Loosening a check needs a recorded user yes.
  Done when: a tower with one failing landing-gear check ends as "stopped: gear 3 failing", never "done", and the receipt names the check.

- **Print a Seldon horizon for each tower** — FEATURE — value 4 — effort M — risk low — category: forecasting
  Why: Kalevala runs four sessions a round under a spend cap, so "how long until finished?" is unanswerable today. Assumption: closed towers give step counts and costs. Show remaining steps and spend as a band from past towers, scored later against the actual finish.
  Done when: `sampo tower eta` prints a band, and a backtest on closed towers hits the actual finish inside the band at least 70% of the time.

- **Add a typed airlock between session steps** — CLEAN — value 4 — effort M — risk low — category: reliability
  Why: "a session that files nothing failed" is a start, but a step can file junk. Each step declares an output schema (files, sections, counts), and the next step starts only after the airlock validates it.
  Done when: a step that writes an empty Mission doc is held at the airlock and is not counted as passed.

- **Run a derelict scan on resume** — FIX — value 4 — effort M — risk low — category: drift
  Why: the plan was formed at an older HEAD, and the map in the pack is already "as of an older HEAD". On resume, re-check each premise (named files, verbs, task ids) against the live tree and mark stale steps for re-planning.
  Done when: renaming a file that a pending step cites makes resume flag that step instead of executing it.

- **Record a black box before every session step** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: timeouts are booked at the cap and capped children lose partial work (T-0831). Append intent, inputs hash and cap before each step. `sampo tower autopsy` reads it after a crash.
  Done when: a SIGKILLed step leaves a record that names the step, its cap and elapsed time.

- **Label every stop with a stop class** — FEATURE — value 4 — effort S — risk low — category: done-ness
  Why: assumption: "stopped" vs "done" are blurred in receipts. Classes: done, capped, held-after-two-failures, blocked-on-user, stale-premise. Each class gets its own next action.
  Done when: the tower page shows a class for every tower and no tower is unlabeled.

- **Seed the plan from a best-in-class capability map** — FEATURE — value 4 — effort M — risk med — category: planning
  Why: the aspect asks for "what a finished, best-in-class version contains". A tool-less child lists the named leaders in the goal's space, and the plan marks each capability as covered, missing or n/a with a reason.
  Done when: a vague goal yields a plan whose capability list cites at least 5 named reference tools, and a cold read finds no templated rows.

- **Replay the plan from the goal at one tier down** — PERFORMANCE — value 3 — effort M — risk low — category: robustness
  Why: assumption: plans that only one model can derive are fragile. Regenerate the decomposition on a cheaper model and diff the step lists, and treat big divergence as an under-specified goal.
  Done when: a goal with two readings is flagged by divergence above a threshold, and a clear goal passes.

- **Wild: Hold a captain's log morning read** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: assumption: unattended climbs are opaque. A short in-voice log of what the tower did overnight, what it decided, and what it still can't say is proven, readable in 30 seconds on the Board or phone.
  Done when: after a night run the log lists each step with its result and an "unproven" line.

- **Wild: Add a precog vote on which step will fail** — FEATURE — value 3 — effort M — risk med — category: prediction
  Why: steps are held after two failures, which is late. Three cheap readers predict the likeliest failing step from the step text and history. The top pick gets a pre-flight check or a smaller cap first.
  Done when: over 20 steps, the predicted-failure set catches more actual failures than a random pick.

- **Wild: Give each tower an Asimov clause list** — SECURITY — value 4 — effort M — risk low — category: guard rails
  Why: a tower rewrites its own plan, and the standing intent must sit over it. A short immutable list (never loosen a done-check, never lower a cap, never touch the exam key) is checked on every plan edit by a script, not by a model.
  Done when: a plan edit that removes a landing-gear check is refused with the clause named.

- **Wild: Draw the plan as a star chart** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: assumption: a plan across days is hard to see. Steps are stars that dim as they close, dependencies are lines, and a stalled step pulses. It works on the web UI and the phone.
  Done when: the page renders a real tower's steps with correct state colours, and an a11y text list carries the same state.

Next question: Which tower stops so far were actually "done", and was that ever checked by someone other than the tower?
Next question: What does a resumed session read first today, and how many tokens does it spend before the first useful step?
