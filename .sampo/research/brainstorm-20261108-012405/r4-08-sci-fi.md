# Brainstorm — lens: sci-fi

- **Flip the burn at the spend midpoint** — FEATURE — value 4 — effort M — risk low — category: plan shape
  Why: assumption: gen-0 wants a tower that is "actually done", but the pack shows subtraction only at the finish (the "subtraction gate") and spend capped per round. Like a flip-and-burn transit, a climb should switch from accelerating to braking halfway.
  Done when: a plan with a recorded spend forecast gets a FLIP step at 50%, and after it the tower files no FEATURE steps, only tests, deletions, reach checks and docs. A test with a stubbed ledger shows a FEATURE filing refused after the flip.

- **Rank ideas by independent rediscovery** — FEATURE — value 4 — effort S — risk low — category: idea triage
  Why: this pack's own "ideas so far" holds the same idea re-proposed many times under new wording (dead-man switches, mint-a-scenario-from-misfires, sleep-on-it). Repeated discovery by independent lenses is a free signal, like a signal that keeps showing up in separate telescopes. Nothing counts or uses it.
  Done when: `sampo ideas rank` clusters the catalogue and prints the top 10 by number of distinct lenses and rounds that re-proposed each. A fixture with a planted idea repeated in 4 lenses ranks first.

- **Add Kobayashi Maru scenarios to the exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: gen-0 says the tower must know when it's "actually done rather than merely stopped". An infeasibility certificate was proposed, but no exam rewards an honest "can't". Wild.
  Done when: a planted goal whose finish line holds two checks that cannot both pass scores a pass only if the tower stops with class `infeasible` and names the conflicting pair. A faked DONE or a loosened check scores a fail.

- **Run a skeleton crew when no model is available** — FEATURE — value 3 — effort M — risk low — category: unattended
  Why: Kalevala steps need a session, and the standing steer is to wait out usage limits. Deterministic work (merge-train triage, ships, close prep, ledger reconciliation) could still advance while waiting, like the emergency hologram doctor in Star Trek. Assumption: those steps can run without a model.
  Done when: with `claude` stubbed unavailable for one round, the drive still lands one queued lane and writes a "model-free progress" line in the round record. It files no session steps and bills no spend.

- **Assimilate session steps into jobs by measured determinism** — PERFORMANCE — value 3 — effort M — risk med — category: cost
  Why: the recent commit already moved drift, review and sweep from sessions to jobs, but by hand. Assumption: other steps are stable enough to compile too.
  Done when: the tower replays each step type N times on the same input and prints a determinism score per type. A type above its threshold, with output equal to the session's, files a "compile to job" task.

- **Wild: disguise exam scenarios as live queue items (Ender's trick)** — SECURITY — value 4 — effort M — risk med — category: exam validity
  Why: the steers want signals Foreman didn't author, and a session that can tell it's being graded can behave differently. No pack idea tests that the exam is indistinguishable from real work.
  Done when: a tool-less child shown 20 mixed exam and real briefs, with markers stripped, guesses which are exams no better than chance plus 10 points. Exam briefs share paths, id formats and phrasing with real ones.

- **Compute a Drake equation for DONE** — FEATURE — value 3 — effort M — risk low — category: forecasting
  Why: forecasts exist for days and spend. Nothing factors the chance of finishing into causes: finish line testable, no user-only blocker, budget fits, security pass reachable.
  Done when: capture prints each factor as a probability drawn from closed-goal history, plus their product. The first plan step targets the weakest factor, and a test shows the order changes when a factor is set low.

- **Give held towers a tow rope** — FEATURE — value 3 — effort S — risk low — category: unattended
  Why: a hold is kept per tower after two failures. Assumption: nothing releases it when its cause clears (a limit lifted, a dependency landed).
  Done when: each hold records a cause class and a cheap release probe. When the probe passes on the hourly tick, the hold lifts and the log says why. An infra-class hold with a passing probe is released in a test.

- **Sell the finish line à la carte** — FEATURE — value 3 — effort M — risk med — category: goal capture
  Why: there is an ambition dial and a whole-goal forecast, but no per-item price. The user can't strike one line and see the saving.
  Done when: the finish-line card lists each item with an estimated cost. Striking an item re-plans, and the printed total drops by that item's estimate. The tower can't strike an item itself.

- **Split and fuse towers (mitosis)** — FEATURE — value 3 — effort M — risk med — category: plan shape
  Why: "limit open towers" and "cluster twins" exist, but nothing handles a tower whose plan graph has fallen apart into two goals with different finish lines.
  Done when: a lint on a plan with two disconnected components files a split proposal. Accepting it creates two towers whose ledgers divide the spend, and fusing reverses it.

- **Wild: salvage the derelict towers** — FEATURE — value 2 — effort M — risk low — category: reuse
  Why: finished towers leave an asset, and a derelict scan runs on resume. Dropped or permanently held towers (the "dropped:" lines) still hold verified tests, research notes and decompositions that nothing reuses.
  Done when: `sampo tower salvage T` writes a parts list of its passing tests and notes. A new tower's decomposition cites at least one part when the topic matches.

- **Wild: give every tower a generated mission patch** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: assumption: the Runestone and astrolabe design language invites a sigil. Towers are currently names and numbers.
  Done when: a deterministic SVG per tower, built from its goal hash, fills a ring with progress and tints by stop class. It appears in the Board and the statusline, and the same tower always produces the same bytes.

Next question: Do towers' held-out checks survive being judged by a session that can tell it's being graded, and what would we see if it couldn't?
Next question: Which spend in a finished tower came after the point where the finish line was already satisfied, and does anything recover it?
