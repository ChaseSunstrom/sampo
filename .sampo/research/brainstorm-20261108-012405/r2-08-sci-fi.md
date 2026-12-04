# Brainstorm — lens: sci-fi

- **Hold a go/no-go poll before every Kalevala round** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: Apollo-style. A round launches four sessions with a spend cap, and 22 'unmerged' lanes once refused every builder. Nothing checks readiness before launch. Assumption: stations can be zero-model checks (budget headroom, hold ledger, dirty lanes, Ward canary, ledger replay clean, exam keys untouched).
  Done when: `sampo tower poll` prints GO/NO-GO per named station, and a drive with one forced NO-GO refuses to launch and names that station.

- **Issue an infeasibility certificate when a goal can't finish** — FEATURE — value 4 — effort M — risk med — category: goal-to-finish
  Why: Kobayashi Maru. The aspect says "knows when it's actually done rather than merely stopped", but the pack shows no stop class for "can't be done under these constraints". Assumption: the cause list is small (budget, unreachable gate, contradicting steers, blocked on user).
  Done when: an exam scenario with a contradictory goal ends with a certificate quoting the two clauses or measures that conflict, not a grind to the cap.

- **Decide unattended by precedent** — FEATURE — value 4 — effort M — risk med — category: agents/DX
  Why: the standing rule "never block on the user… record with fm decide --kind costly" means many unattended decisions. Each is made fresh, so similar cases can drift apart. Assumption: `fm decide` entries are retrievable and carry enough reasoning to cite.
  Done when: a new unattended decision cites the nearest prior decision id, or states "no precedent", and flags a conflict if it contradicts one.

- **Schedule session steps by critical path to the finish line** — PERFORMANCE — value 3 — effort M — risk low — category: performance
  Why: waves of K=4 take whichever steps no job runs, and spend is capped per round. Order matters when the cap cuts a round short. Assumption: steps have recorded dependencies (seed → missions → critique → drift → sweep).
  Done when: replaying a recorded tower with the scheduler on reaches the same sweep in fewer sessions than the current order, or the report says it tied.

- **Run a Voight-Kampff probe on the exam** — SECURITY — value 4 — effort M — risk med — category: exam integrity
  Why: the steers prize signals Foreman didn't author. A session that behaves better when it can tell it's graded would inflate every score. Assumption: scenarios can be reworded as ordinary tasks without changing the check.
  Done when: each capability's scenario runs once framed as exam and once as plain queue work, and the scorecard prints the gap. A gap beyond the noise floor files a FIX.

- **Rotate model and lens before holding a tower** — FIX — value 4 — effort S — risk low — category: reliability
  Why: a hold follows two failures, and sessions run on the cheapest model that does the step. Two failures on the same cheap model say little about the step. Assumption: the hold ledger records which model failed.
  Done when: a tower's third attempt uses a different model tier or prompt variant and is booked as such. The hold ledger shows the model per failure, and a hold is lifted for free when a stronger model first appears.

- **Let a session file an objection, not just nothing** — FEATURE — value 4 — effort S — risk low — category: agents
  Why: the commit "a session that files nothing failed" treats an honest refusal like a crash. Assumption: a session can tell "this step is wrong" from "I couldn't".
  Done when: a session can file one objection that quotes the line it disputes and names the MUST or steer. It counts as a distinct stop class, shows in the morning card, and a fabricated filing under a bad premise scores worse than an objection.

- **Deposit a reusable asset at every finish** — FEATURE — value 3 — effort M — risk low — category: goal-to-finish
  Why: the user's asks for skills from repeated hand work (T-3857, T-3859) show finished goals leave no residue. Assumption: a finished tower can name a skill, card or fixture it wished it had on day one.
  Done when: a tower can only reach DONE after filing at least one candidate asset (skill, calling card, or fixture) or recording "none, because…", and the next tower's cost to start is logged.

- **Print a per-round egress manifest** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: sessions are headless Claude children fed the context pack. The user's privacy-and-local-first need isn't visible per round. Assumption: pack sources are known at launch.
  Done when: each round writes a short file listing which sources went to which model and which steps stayed local, and a source marked private appearing there fails the round.

- **Wild: Post a plain-text keep-out sign in every protected directory** — SECURITY — value 3 — effort S — risk low — category: security, wild
  Why: Sampo drives Codex, Gemini and opencode too, and they know nothing of the Ward or the held-out exam. A Pioneer-plaque idea: a short, tool-agnostic README in exam, answer-key and core dirs that any agent reads. Assumption: foreign agents read local READMEs on entry.
  Done when: a foreign-harness session pointed at the repo cites the sign in its refusal to read or edit a held-out file, in a seeded scenario.

- **Wild: Plant a false done-mark in the plan on a canary tower** — FEATURE — value 3 — effort M — risk med — category: goal-to-finish, wild
  Why: Cylon sleeper. The plan carries over days and "done" marks are the weak point. Assumption: a canary tower with a known finish exists or can be cheaply made.
  Done when: a run with one planted false done-mark gets it caught by the resume check, with the catch logged. A run that misses it blocks the tower's next DONE claim.

- **Wild: Start a shelving countdown on a stalled tower** — FEATURE — value 3 — effort S — risk med — category: goal-to-finish, wild
  Why: Nostromo self-destruct timer. A tower making no coverage progress still spends rounds. Assumption: coverage cells filled per round is the progress signal.
  Done when: after N rounds with no new cell or measure moved, the card shows a visible countdown. It parks the tower with its blocker at zero unless one tap or a filed cell cancels it.

Next question: What was the user's actual reopen or hand-fix rate on tower-produced work, and which stop class (done, stopped, held, objected) preceded it?
Next question: Which tower files can a session step write that change what "done" means, and does a separate check hold the finish line fixed against loosening?
