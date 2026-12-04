# Brainstorm — lens: blind spots

- **Put hand interventions on the scorecard** — FEATURE — value 5 — effort M — risk low — category: observability
  Question missed: "What does the operator still do by hand, and how often?" T-3857, T-3859 and T-3867 are all hand work found after the fact.
  Why: the pack shows hand closes, hand restarts of sampo-live, hand merges and train triage on 2026-11-08, and nothing counts them. Assumption: hand actions leave traces in the session log, git and shell history.
  Done when: `sampo scorecard` prints weekly counts per class (hand close, hand restart, hand merge, hand-edited state), and the hourly tick files a task when one class crosses its bar.

- **Rank toil by tool calls saved and draft the top verb** — FEATURE — value 5 — effort M — risk med — category: toil to verb
  Question missed: "Which routine costs the most turns, regardless of whether anyone asked for it?"
  Why: T-3867 and T-3859 describe routines done in many tool calls. No earlier idea ranks them by turns × context before drafting a macro or skill. Assumption: `sampo repeats` can group multi-step sequences.
  Done when: running it on the last week's sessions lists at least 5 candidate routines with call counts, and one becomes a skill or verb draft that replays the hand-close sequence.

- **Reconcile long-lived processes after an update** — FIX — value 5 — effort M — risk med — category: update lifecycle
  Question missed: "After the code changes, what is still running the old code?" T-3874 only covers fetching and migrating.
  Why: sampo-live served stale code for hours (T-3659, T-3662), and parlor's session never saw a new skill.
  Done when: after `sampo update`, every Sampo service, drive and known session is either restarted, queued for restart at a quiet moment, or named in `sampo doctor` as stale, and a test with a deliberately stale service shows it.

- **Add `sampo update --rollback` and an uninstall that leaves nothing** — FEATURE — value 4 — effort M — risk med — category: lifecycle
  Question missed: "What is the way back out of the update and the install?"
  Why: T-3881 to T-3883 build the forward path (update, auto-update, install.sh). The pack has no rollback, uninstall or eject, and auto-update on by default raises the stakes.
  Done when: update → rollback restores the previous commit and a state snapshot, and `doctor` is green. On a fresh container, install → uninstall leaves no Sampo files, units or hooks.

- **Run install and update in a clean-room matrix in CI** — SECURITY — value 4 — effort M — risk low — category: install reliability
  Question missed: "Who has never run this installer: new distro, no claude on PATH, a proxy?"
  Why: T-3883 rewrites install.sh with numbered steps. The standing rule says Sampo works with no claude on PATH, and I assume nothing tests that on Arch, Debian and macOS.
  Done when: a CI job runs install.sh, `sampo update` and `sampo doctor` in containers for 3 or more OS images, with and without claude, and fails on any step label that differs from the summary line.

- **Show a plain-words "what changed for you" after each update** — FEATURE — value 4 — effort S — risk low — category: delight
  Question missed: "How does the user learn what an automatic update changed?"
  Why: auto-update is silent by design (T-3882), and the user already asks for plain receipts (T-0795). Assumption: commit subjects carry T-ids that map to task titles.
  Done when: the next session after an update opens with at most 5 lines naming user-visible changes and any new skills, with a link to the full list, and nothing when nothing user-visible changed.

- **Version-pin each Kalevala round and refuse a mixed-version round** — FIX — value 4 — effort M — risk med — category: unattended consistency
  Question missed: "What if Sampo updates while a long unattended run is in flight?"
  Why: Kalevala now drives sessions in waves, and auto-update can swap code between sessions of one round. Assumption: no pin exists today.
  Done when: a test updates the code mid-round and the round either finishes on the pinned version or stops cleanly and records why.

- **Quarantine drafted skills until a replay shows they would have helped** — SECURITY — value 4 — effort M — risk med — category: skill lifecycle
  Question missed: "What stops a self-drafted skill from being wrong, stale or never used?"
  Why: T-3859 lets Sampo draft skills unasked, and T-3858 wants usage measured per model. Nothing covers retirement.
  Done when: a drafted skill stays inactive until a replay of the sessions it came from shows fewer tool calls with it than without. It auto-retires after N unused weeks, and the retirement is logged.

- **Test every skill on a small model and a big one** — FEATURE — value 3 — effort M — risk low — category: skill quality
  Question missed: "Does a skill that works for Opus work for Haiku or a local model?"
  Why: T-3858 says skill routing must work for every model, but I assume no parity check exists.
  Done when: `sampo skill check` runs each skill's fixture on 2 models and flags any where the small model's result differs or its call count is more than 2× larger.

- **Warn about version skew across the user's machines** — FEATURE — value 3 — effort M — risk low — category: devices
  Question missed: "Is the code in front of me the code the other machine is running?"
  Why: assumption: the user runs Sampo on a desktop, a server and possibly a phone, and the live page, sessions and lanes already drifted on one box.
  Done when: `doctor` prints each known host's version and plugin name, and flags one that is more than N days or a rename behind.

- **Wild: Record a hand session as a macro** — FEATURE — value 4 — effort L — risk med — category: toil to verb
  Why: wild — the user does hand merges and restarts in their own terminal, which no agent sees. A `sampo record` mode would turn the next one into a draft verb with a replay test.
  Done when: recording a 6-command routine produces a verb that repeats it on a scratch repo with the same end state.

- **Wild: Keep a toil museum** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild — a page listing every hand action Sampo has since absorbed, with the date and the minutes saved. It makes the shrinking toil visible and motivates the next one.
  Done when: each closed "hand work" task adds an entry, and the page shows a running total.

- **Wild: Fire a monthly "pretend I'm new" run of the whole lifecycle** — FEATURE — value 3 — effort M — risk low — category: lifecycle
  Why: wild — the tower or a trigger installs, updates, migrates the rename and uninstalls in a throwaway home directory, then files a task for anything that surprised a cold reader.
  Done when: a scheduled run produces a report with step timings and zero residue, or a filed FIX.

Next question: Which Sampo changes reach a user only because they run `sampo update`, and what do they see if the update fails halfway?
Next question: Is there any routine the user does outside every agent session (terminal, browser, phone), and how would Sampo learn about it?
