# Brainstorm — lens: unspoken needs

- **Resume the user's own place after a restart** — FEATURE — value 4 — effort M — risk low — category: resume
  Why: The pack shows the user repeatedly asking Sampo to pick work back up after a sync, reboot or limit. Assumption: what gets restored is the agent's session, not the file, line and open question the user had in view.
  Done when: after `sampo safe` and a simulated restart, the first session opens on the file and unanswered question the user last had focus on, checked by a fixture.

- **Keep a promise ledger of what Sampo said it would do** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: The user keeps asking "did you do X?" in different words. Assumption: Sampo's "I'll do X" in session text is never tracked, so unmet promises are invisible until the user notices.
  Done when: a stated promise that does not close within one tick appears in `sampo status` with its session id, and clears when a matching change lands.

- **Title every tower and lane in the user's own words** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: The Board and the status output show ids like T-3933, but the user writes in plain sentences. Assumption: the user has to translate ids back into what they asked for.
  Done when: every open item in `sampo status` shows the first sentence of the user's request, verbatim, with the id shown only on hover or with `--ids`.

- **Undo by describing the thing** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: The user refers to past work by description ("the thing about the ward"), not by id. Assumption: they want to undo by naming what they remember, with one confirmation.
  Done when: `sampo undo "<description>"` resolves to the single matching receipt in a fixture of 20 receipts, shows it, and acts only after one yes.

- **Show the other machine as a tile with its sync age** — FEATURE — value 3 — effort S — risk low — category: multi-machine
  Why: The pack has the user managing the JARVIS box's session and sync by hand. Assumption: there is no single view of both boxes showing which is behind.
  Done when: the Board shows a JARVIS tile with last-sync age, the Sampo version it runs, and whether its session was carried on.

- **Let the user leave a three-line morning order** — FEATURE — value 4 — effort S — risk low — category: handoff
  Why: The user gives instructions at the end of a day that they expect to be done by morning. Assumption: those end-of-day wishes get lost or re-asked.
  Done when: three lines written at night appear first, in order, in the next morning card, and each is marked done, blocked or not started.

- **Order the morning read by what the user would regret skipping** — FEATURE — value 4 — effort M — risk low — category: review
  Why: The pack asks whether the user reads self-edit receipts or only the outcome. Assumption: they read the outcome and skip the rest, so the few risky changes need to surface first.
  Done when: the morning card lists at most three files ranked by a risk score, and in a fixture with one hidden risky edit that edit ranks first.

- **Keep a consent timeline of every yes** — FEATURE — value 3 — effort S — risk low — category: consent
  Why: The user has given standing grants (push, install, unattended scope) that they may forget. Assumption: they can't easily see what they have agreed to, or what each grant has been used for.
  Done when: `sampo grants` lists every yes with its date, scope, last use and remaining spend, and a grant with no use in 30 days is marked stale.

- **Count an unasked "you were right" as a positive label** — FEATURE — value 3 — effort S — risk low — category: feedback — wild
  Why: The user rarely says thanks. Assumption: the moments they leave a result alone, or move straight to the next task without edits, are an approval signal Sampo never records.
  Done when: a closed unattended result with no user edits or reverts within 24 hours is logged as accepted and counted in the scorecard.

- **Read the focus from the terminal's own input rhythm, locally** — FEATURE — value 3 — effort M — risk med — category: attention — wild
  Why: Sampo interrupts the user without knowing whether they are busy. Assumption: keystroke timing in the user's own terminal, kept on this machine and never sent anywhere, is enough to tell busy from idle.
  Done when: with the feature on, the interruption budget drops to zero while typing bursts are detected in a recorded fixture, and no keystroke content is written to disk.

- **Hold a two-box overnight debate and file the verdict** — FEATURE — value 2 — effort L — risk med — category: orchestration — wild
  Why: The pack asks for decisions made from several viewpoints. Assumption: a short, bounded argument between this box's Sampo and JARVIS's, read by the user in the morning, would surface disagreements a single run hides.
  Done when: a nightly run produces one verdict file that names each disagreement and its cost, capped at 10 minutes and a set token budget.

Next question: Which of these does the user already do by hand every day (the morning read, the grants check, the undo), so the first build goes where the toil is measured, not guessed?

Next question: When the user says "carry its session on," do they mean the conversation, the open files, or the next step, and which one would they notice first if it were lost?
