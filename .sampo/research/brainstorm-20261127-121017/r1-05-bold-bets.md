# Brainstorm — lens: bold bets

- **Rescue dirty lanes into commits, not refusals** — FIX — value 5 — effort S — risk low — category: reliability
  Why: 22 lanes with uncommitted files are never taken back by `serve._kept_lanes` (cause B).
  Done when: a fixture lane with three uncommitted files gets a rescue commit on its own branch, resumes, and reaches a reviewable state with no human step.

- **Give lens reviewers a read-only snapshot instead of a tool allowlist** — FIX — value 5 — effort M — risk low — category: security
  Why: the pilot's lens reviewers are denied Read/Grep outside their allowed dirs, and the cheap lens then answers "changes needed" (cause E; T-6296, seen on T-7386, T-5960, T-6032).
  Done when: a lens run on a fixture lane reads a file outside the old allowlist and returns a real verdict, and any denial appears as an error line, never as "changes needed".

- **Run the review pilot on a local model and send only disputes to Claude** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: assumption: the local model matches the Claude pilot's verdicts on replayed lanes. Weekly usage is on pace to run out about 28 h early, and the cheap lens already runs on Haiku.
  Done when: on 20 replayed lanes the local verdict matches the Claude verdict on at least 90%, and Claude calls per land fall in the runner's log.

- **Let a stuck lane ask the user one question with its options** — FEATURE — value 3 — effort M — risk low — category: user value — wild
  Why: wild. Blocked and recovery-capped lanes (12 blocked, 5 at the cap) currently wait with no task filed and no question asked.
  Done when: a blocked lane produces one question with at most three options, and each option names the action it triggers.

- **Make the pilot argue for the builder before it may reject** — FEATURE — value 3 — effort M — risk med — category: reliability — wild
  Why: wild. Fail-closed rejections (causes E and F) block lanes on verdicts nobody can check, so a rejection must first quote the builder's strongest reply.
  Done when: every rejection carries a quoted builder argument and a reason, and a rejection missing either is downgraded to a fix-round note.

- **Speak an ask into the queue from anywhere** — FEATURE — value 3 — effort M — risk med — category: devices — wild
  Why: wild. The user wants tasks captured without typing them, and a spoken line is the one capture path that works in a car.
  Done when: a ten-second recording transcribed on-device becomes a verbatim intake task with the transcript attached, and no network call is made.

- **Learn standing decisions from repeated picks** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: the steer list shows the user restating the same rules across sessions (the "Retire superseded steers" and "Compile standing steers" ideas stop at storage, not at proposing).
  Done when: after three identical picks on the same kind of decision, a proposed standing rule appears with a one-click accept, and nothing is applied without that click.

- **Pair every hot-path NUMBERS gap with a return to its builder** — FIX — value 4 — effort S — risk low — category: reliability
  Why: a hot-path lane with an empty NUMBERS line blocks with no prompt back to its builder (cause F; T-7386 is blocked on it).
  Done when: a hot-path lane with an empty NUMBERS line is handed back to its builder with the exact missing line named, within one runner pass.

- **Cut the close form to three fields for low-risk lanes** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: about 52 lanes need a hand close for missing docs, lesson, why-not-caught, NUMBERS or proof fields (cause C).
  Done when: a fixture lane under 20 lines with no hot-path files closes with no hand step and no missing-field error.

- **Infer verify commands from the repo's manifests** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: cause C lists verify commands that match no tests, and smoke commands that are not configured.
  Done when: on python, node and rust fixture repos the inferred verify command runs at least one test each, and any command matching nothing is reported at intake.

- **Ship the Board as one offline HTML file** — FEATURE — value 3 — effort S — risk low — category: devices
  Why: assumption: the user checks the Board from places without a network (the trip, the phone in a bag), and the existing live Board needs the watcher running.
  Done when: the file opens with networking disabled, renders the last snapshot, and shows when that snapshot was taken.

Next question: Which lanes show a kept or dirty state for longer than one runner pass, and did those lanes ever reach trunk without a hand step?
Next question: When the local pilot and the Claude pilot disagree, which one did the user later overrule, and would that record show which model is trusted for which kind of lane?
