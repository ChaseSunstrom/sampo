# Brainstorm — lens: unspoken needs

- **Fix the $0 spend stop so free local jobs still run** — FIX — value 5 — effort S — risk low — category: night bench
  Why: The pack says the spend stop (night_usd >= limit) fires on the first job at a $0 limit, so 0 >= 0 ends the night before the bench has run since 2026-11-06, even though local jobs cost nothing.
  Done when: with limit 0 and only zero-cost local jobs queued, the night runs at least one job and night_usd stays 0.

- **Print every night stop rule with its cost in the morning card** — FEATURE — value 4 — effort S — risk low — category: morning card
  Why: The user found out the night was skipped only by its absence, so a stopped night gives no reason. Assumption: a rule that names its threshold and the work it skipped would have been seen.
  Done when: a night stopped by any rule prints the rule, its threshold, its actual value and the jobs skipped in the morning card.

- **Carry the user's relays to JARVIS with delivery receipts** — FEATURE — value 4 — effort M — risk med — category: cross-box relay
  Why: The user relays messages to JARVIS by hand and `sampo conductor send` now exists, but the sender gets no delivery receipt and no reply.
  Done when: a send to JARVIS returns delivered or failed, and its reply lands in the sender's session without a second send.

- **Preview what `sampo safe` will interrupt before it runs** — FEATURE — value 4 — effort S — risk low — category: restart safety
  Why: The user asked for one command before a restart, and the pack shows they want the next session to pick everything up. Assumption: they also want to know what pauses and how long it takes to resume.
  Done when: `sampo safe --dry-run` lists each lane and session it would pause with its resume step, and changes no state.

- **Keep a standing-orders register with last-run and next-due times** — FEATURE — value 4 — effort M — risk low — category: recurring work
  Why: The user states recurring jobs once (keep JARVIS in sync, reload its plugins, run the bench nightly), and nothing shows when each last ran or is next due.
  Done when: each standing order shows its last run and next due time, and a missed due date adds one line to the Board.

- **Send the night's result to the phone as one line** — FEATURE — value 3 — effort S — risk low — category: notifications
  Why: Assumption: the user wants the night's outcome without opening the Board, and the pack lists the morning card only.
  Done when: a finished night sends one notification under 120 characters that states the result or the stop rule that ended it.

- **Open the Board on the panel the user last used** — FEATURE — value 2 — effort S — risk low — category: ui
  Why: Assumption: the user checks the night and the box before anything else, and the pack lists which surfaces they open daily as an open question.
  Done when: after three consecutive opens of the same panel, the Board opens on it, shown by a fixture test.

- **Wild: have the two boxes trade a letter at each close** — FEATURE — value 3 — effort S — risk low — category: cross-box handoff
  Why: wild. Each box writes five lines at close (what ran, what is stuck, what it needs from the other), so the other box and the user start from the same facts.
  Done when: after each close a letter exists on both boxes, and the next session's start line quotes the letter's first line.

- **Wild: mirror a remote session's resume capsule to this box** — FEATURE — value 3 — effort M — risk med — category: failover
  Why: wild. The user manages JARVIS's session and carries it on after each sync, so if JARVIS goes dark this box holds no copy of its state.
  Done when: with JARVIS unreachable, `sampo resume --dry-run` loads the last mirrored capsule and names what it would continue.

- **Wild: give every relay an expiry and a return address** — FEATURE — value 3 — effort S — risk med — category: reliability
  Why: wild. A relay sent before a reboot may land on a box that has forgotten the thread, so the sender hears nothing.
  Done when: a relay past its expiry returns an expired receipt to the sender instead of being delivered.

Next question: Which of the user's recurring asks are said once and never repeated, and do the standing orders they imply still hold on the current build?
Next question: Does the user check the night on the phone or the Board first, and what do they do in the first ten seconds after reading it?
