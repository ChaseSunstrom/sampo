# Brainstorm — lens: unspoken needs

- **Run safe on its own when a reboot is pending**: FEATURE — value 4 — effort S — risk low — category: reliability
  Why: The user asked for `sampo safe` before a restart and `sampo recover` after silent reboots, so they bracket every restart by hand. The host usually knows a reboot is pending (installed kernel differs from the running one, or an update leaves a reboot-required marker) before anyone types a command. assumption: that signal is readable without root.
  Done when: a fixture reporting a newer installed kernel makes the next tick write a safe receipt, and the first session after boot opens with a Next line naming `sampo recover`.

- **Read a re-ask as a verdict on the last answer**: FEATURE — value 4 — effort M — risk low — category: user value
  Why: The pack's asks come back in new words (the night bench, tower holds, install queue), and each restatement starts fresh work. A restated request usually means the last answer missed the point. The "Why was it missed" ask shows the user wants that gap explained, not repeated.
  Done when: a request whose words match a closed task from the last 14 days shows that task's result and its close reason before any new work starts, and a second ask in that window is logged as a miss against the first.

- **Echo each noun back as the one object it means**: FEATURE — value 4 — effort S — risk low — category: user value
  Why: The user says "the box", "the night's bench", "the morning card" and "like last time". Each points into state, and a silent wrong guess syncs the wrong machine. assumption: these nouns map to a small set of objects (machines, runs, cards) already in the state folder.
  Done when: 20 real phrases from the pack each resolve to one target, with a one-line echo ("reading 'the box' as JARVIS") and a flip command. An ambiguous phrase takes the most recent match and says so, without stopping to ask.

- **Map each clause of the user's sentence to the change that answers it**: FEATURE — value 4 — effort M — risk low — category: user value
  Why: The "Noticed:" line gap in the pack shows builder notes dropping out between steps. Asks such as T-3874 part 3 bundle several requirements into one message, and the clause that gets dropped is the one the user notices. assumption: intake can split a request into clauses reliably.
  Done when: a multi-clause ask closes with a receipt listing each clause, the commit or test that answers it, and any clause with no answer. A close with an unanswered clause fails.

- **Hold back a reserve for the user's typed turn**: FEATURE — value 4 — effort S — risk med — category: reliability
  Why: The usage governor paces the drive against the weekly window, and the drive can spend the headroom the user needs for their own message. The pack's ask to hold when projected spend would pass about 95% shows the governor is already the right place for this. assumption: the drive and the interactive session share one usage pool.
  Done when: with the drive paused at the reserve line, a message the user types still runs, and the receipt records how much reserve it used.

- **Give each request one owner across the user's machines**: FEATURE — value 3 — effort M — risk med — category: reliability
  Why: The user runs this box and JARVIS, and the same request typed on both can make two tasks and two lanes. The conductor-send ask shows the user already routing messages between them by hand. assumption: both boxes can read one shared claim record, such as a git ref or the synced state.
  Done when: the same request typed on both boxes within 10 minutes yields one task, and the other box shows "claimed by <box>" instead of starting work.

- **Restore the user's place, not only the session**: FEATURE — value 3 — effort S — risk low — category: devices
  Why: After restarts and syncs the user returns to a session and then has to find the file, pane and line they were on. The ask to carry the session on after each sync shows how much that costs. assumption: the terminal or editor exposes the current file and cursor.
  Done when: after a simulated restart, the first screen shows the last file and pane with the line the user was on, and one key dismisses it.

- **Answer "is JARVIS fine?" from a dated snapshot, not a live call**: FEATURE — value 3 — effort S — risk low — category: observability
  Why: The user asks about the remote box in passing, and a live network probe for each status question is slow and can fail. The pack already keeps a dated remote sync, so the answer exists locally. assumption: the last sync record holds enough status fields.
  Done when: a status question about a remote returns the snapshot's age and fields in under a second with no network call, and it says "stale" past a set age.

- **Wild: a fever chart of the user's "still" and "again"**: FEATURE — value 3 — effort S — risk low — category: observability
  Why: The user's pushback repeats in their own words ("still", "again", "why does"), and the context pack's thin-areas list never sees tone at all. The user's frustration is the strongest priority signal available. Wild: plot each topic the user has restated as a rising line, and sort the next round by it.
  Done when: a topic the user has restated three times shows a rising line on the Board, and the next round's brief lists that topic first.

- **Wild: a sealed "what I'd really want" note before sleep**: FEATURE — value 2 — effort S — risk low — category: delight
  Why: The user's steers are short and imperative, so what they'd want overnight rarely gets said. Wild: the user writes one unpolished sentence before bed. Sampo seals it and reads it only when the next round starts, then reports which plan line it moved. assumption: the user writes it if it takes ten seconds.
  Done when: no round reads the sealed note before the next session start, and the morning card names the plan item it moved or says it moved none.

- **Wild: ask "would you have picked this?" beside the user's closest past choice**: FEATURE — value 3 — effort S — risk low — category: user value
  Why: When Sampo makes a pick the user didn't ask for, the user has to judge it from nothing. Their own closed decisions are the nearest mirror. The pack's "decide unattended by precedent" covers how Sampo chooses, not how the user checks the choice afterwards. Wild: each unattended pick goes on the morning card with the user's nearest past pick, and one yes or no.
  Done when: an unattended pick without a user yes or no appears on the morning card with its nearest past pick, and a "no" writes a steer scoped to that area.

Next question: Does a re-ask mean "this missed" or "I'm checking progress"? The answer decides whether the verdict in the re-ask idea is a miss or a status poll.
Next question: Which of the user's nouns ("the box", "the bench") are stable enough to store as names, and who gets to rename them?

Answers to earlier questions: the user reads the morning card closely. Their asks quote specific lines back ("Noticed:", "the night's bench"), so per-line receipts are read, while the self-edit receipts have no sign in the pack that they are.
