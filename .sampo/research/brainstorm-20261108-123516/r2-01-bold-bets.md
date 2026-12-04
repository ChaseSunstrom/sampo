# Brainstorm — lens: bold bets

Bold-bet ideas for Sampo, built from the pack's evidence (open T-1382 and T-1331 research, the Genesis steers, the blind-spot list, and the user's asks for sampo conductor send, lane accept, safe, recover and the Ward).

- **Ship a Sampo Gateway that every harness calls through** — FEATURE — value 5 — effort L — risk high — category: orchestration
  Why: the pack's orchestration note (T-3933) and the conductor send verb (T-3932) show messages are routed per session by hand; a single gateway would make Claude Code, Codex, Gemini and opencode one queue with one ledger. wild
  Done when: a task filed once through `sampo ask` is picked up by two different harness adapters, and both results land in one ledger line each.

- **Make the decider an adversary in the funnel** — FEATURE — value 4 — effort M — risk med — category: quality gate
  Why: the Genesis steers already ask for a held-out third and cold reads; a model whose only job is to kill candidate moons (not to rank them) turns the existing cold-read ladder into a live gate. assumption: the cold-read verdicts are stored and comparable.
  Done when: on a replayed set of 20 closed moons, the adversary kills at least one moon that later produced a FIX, and the kill reason names the quoted clause.

- **Run an unattended "Sampo is gone" drill each week** — PERFORMANCE — value 3 — effort S — risk low — category: reliability
  Why: the pack repeatedly lists asks the user had to make by hand (T-3929, T-3930, T-3931); disabling every Sampo capability for one live session and logging the hand-work measures how much the user actually depends on it. wild
  Done when: a weekly report lists every manual step taken during a session run with the drill switch on, and the count is written to `sampo doctor`.

- **Ship the zero-model kNN oracle as the product's default decider** — PERFORMANCE — value 4 — effort M — risk low — category: decision
  Why: the pack contains many model-slot ideas but none that have beaten a no-model baseline; retrieval over closed briefs (already in state) needs no GPU and fails safe. assumption: closed briefs carry outcome labels.
  Done when: `sampo decide` runs with Ollama stopped, answers or abstains in under 100 ms on the 2.4 GB state, and the bench shows its agreement with the user's accepted choices.

- **Train the decider only on the user's undo** — FEATURE — value 4 — effort M — risk med — category: learning
  Why: many pack ideas ask for training labels; the user's own reverts and `sampo undo` events are the only ground truth that nobody has to hand-label. wild
  Done when: a head trained on undo events beats the kNN oracle on a held-out month, or it is not adopted and the report says so.

- **Turn the Ward into a readable rulebook** — SECURITY — value 4 — effort M — risk low — category: safety
  Why: the Ward's false refusals are a recurring user pain (blocked `Tokens.svelte` as a credentials file), and rules compiled into a readable file are easier to correct than a model. wild
  Done when: every Ward rule prints its origin and a one-line reason via `sampo ward explain <command>`, and the Tokens.svelte case passes after the rule is fixed.

- **Make `sampo` with no arguments answer one question: what needs you** — UI — value 4 — effort S — risk low — category: user value
  Why: the user repeatedly asks for recovery after reboots and an "ask nothing mid-run" rule; one line that says what waits on them, or "nothing", fits the standing rules exactly. assumption: the drive state is readable without a model.
  Done when: with two open asks and no others, `sampo` prints exactly two lines and exits 0.

- **Give the morning card a "what I declined and why" line** — UI — value 3 — effort S — risk low — category: transparency
  Why: standing rules ask for decisions to be recorded with `fm decide`; surfacing the declined options in plain words makes the unattended choices reviewable. assumption: decisions are stored with their alternatives.
  Done when: the morning card for a night with three declined options shows all three with their reasons.

- **Run the whole Sampo stack as a two-box league** — PERFORMANCE — value 3 — effort L — risk med — category: quality measurement
  Why: the JARVIS box already runs its own Sampo; the user has asked to keep it in sync. Running two stacks on the same backlog gives a real, outside measure of whether a change helped. wild
  Done when: one shared backlog of 10 tasks is finished by each box, and the league table prints time, tokens and first-pass pass rate for both.

- **Let the user type "I meant X, not Y" and watch it propagate** — UI — value 4 — effort M — risk low — category: correction
  Why: the pack records the user repeatedly correcting Sampo's reading of their asks; a single correction that updates the steer, the brief and the decider is the fastest fix. assumption: steers are stored with their source words.
  Done when: after the correction, the next `sampo decide` on the same brief uses the new reading and the steer file shows the change with the user's words.

- **Keep a "what would break if I said no" check on every stored steer** — FEATURE — value 3 — effort S — risk low — category: steering
  Why: the Genesis steer list has many standing rules that conflict (e.g. "ask nothing" and "never block on a process question"); an automatic conflict check at store time surfaces them before they bite. wild
  Done when: storing a steer that contradicts an existing standing rule prints both rule IDs and does not store until the user confirms.

- **Replace the 2.4 GB state folder with one `sampo.sqlite` file** — CLEAN — value 3 — effort L — risk high — category: simplicity
  Why: the state tree is the source of slow hooks and of several durability bugs in the pack (volatile paths, torn writes); one file with transactions removes that class. assumption: migration with a backup and an undo path is feasible.
  Done when: `sampo doctor` reports one state file, the migration round-trips the existing state byte-identically on a copy, and hook p95 is measured before and after.

- **Make every model verdict a git object** — SECURITY — value 3 — effort M — risk med — category: provenance
  Why: the pack asks for replayable proof chains and undo; storing each verdict as a git object with its inputs gives diffing and replay from the repo alone. wild
  Done when: `git cat-file` on a verdict's object returns the input hash, model id and output, and replaying it gives the same output on the same machine.

- **Show "minutes given back this week" in the status line, net of false alarms** — DELIGHT — value 3 — effort S — risk low — category: user value
  Why: the pack asks for "caught before you saw it" and for a measure of what the user does not have to do; a net figure with false alarms subtracted is the honest version. assumption: close receipts record time saved.
  Done when: the status line shows one number that equals the sum of close-receipt savings minus the false-alarm cost for the week, computed from the ledger, and the number matches a hand recount on one week's data.
