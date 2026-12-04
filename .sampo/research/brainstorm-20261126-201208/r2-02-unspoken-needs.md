# Brainstorm — lens: unspoken needs

- **Turn "and a few other things" into a named list** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: The user named one line and left the rest for Sampo to find. Assumption: they don't want to report each one. This applies to any vague plural, beyond transcript rows.
  Done when: a capture containing "other things" produces enumerated siblings, and finish is refused until each has a fixed, native or not-reachable verdict with evidence.

- **Prove the fix reached the user's open terminal** — FIX — value 5 — effort M — risk med — category: delivery
  Why: Assumption: a landed mod change may not affect a running session or installed plugin cache, so the user would see the same ugly line after "done".
  Done when: close-out shows the running mod's version matching the landed commit, or states the one action (reload or restart) still needed.

- **Require a picture of the complained-about screen** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: The complaint is visual, and the listed UI tests alone don't show what a real terminal paints (see T-1217's #262626 background).
  Done when: a visual task cannot finish without before and after cell captures from a real pty showing the quoted text.

- **Purge old names and old looks from live output** — CLEAN — value 4 — effort S — risk low — category: consistency
  Why: The rename steer covers visible surfaces, yet `foreman-ui.test.tsx` and "Foreman-ui pane" remain. Assumption: some of this leaks into rows, which reads as the same inconsistency. Aliases keep working.
  Done when: a rendered-session check finds no "Foreman" in user-visible text outside history and quoted aliases.

- **Drive terminal and site from one theme source** — FEATURE — value 4 — effort M — risk med — category: design system
  Why: The user chose a look to carry through "tokens… and the UI". Assumption: the terminal mod keeps its own colours, so each new look leaves it behind.
  Done when: changing one token changes both a site page and a transcript row snapshot.

- **Retire superseded steers** — FIX — value 4 — effort S — risk med — category: steering
  Why: Direction 1 Kirjokansi, the three-direction fusion and the illustrated forge are all listed "still in force". An agent styling a row could follow the wrong one.
  Done when: a newer steer marks the one it replaces, and briefs include only the survivor.

- **Collect everything only the user can unblock onto one sheet** — FEATURE — value 5 — effort S — risk low — category: user time
  Why: The user bans mid-run interruptions, while blocked items wait (T-0325 needs a `sudo pacman` command; T-0336 needs real CLIs).
  Done when: one report lists each blocker with its exact command or yes/no and the work it frees; completing one requeues those tasks automatically.

- **Greet the returning user with what changed for them** — FEATURE — value 4 — effort M — risk low — category: absence
  Why: Unattended 16-wide runs and "report artifacts with the link" imply long absences. Assumption: reconstructing outcomes from the transcript is tiring.
  Done when: the first prompt after hours idle shows a short styled digest: visible changes, failures, decisions taken for the user, and links.

- **Treat a repeated complaint as a failed fix** — FEATURE — value 4 — effort M — risk low — category: outcomes
  Why: Trunk-red asks recur, and finished-lane stalls were a missed ask. A second report means the earlier check was wrong.
  Done when: a capture matching a closed task reopens it with the old proof attached and requires a check that fails on the recurrence.

- **Let a local vision model hunt visual mismatches overnight** — FEATURE — value 4 — effort L — risk med — category: local QA
  Why: wild. The steer says local models only, and JARVIS already takes review chores. Assumption: a local vision model is available. It can judge "doesn't look like the rest", which cell tests miss.
  Done when: on screenshots with five planted style breaks it finds at least four, with at most one false alarm, using no Claude calls.

- **Show an "Is it insane yet?" scoreboard** — FEATURE — value 5 — effort M — risk low — category: ambition
  Why: wild. Claude benchmarks wait until the user calls Sampo "genuinely insane". Assumption: they would value seeing evidence toward that, built only from local-model results and real outcomes. Only the user pronounces it.
  Done when: a page shows measured feats, trend and weakest area, and never runs a Claude benchmark or declares the verdict itself.

- **Have the next ask half-built before it arrives** — FEATURE — value 4 — effort L — risk med — category: anticipation
  Why: wild. The asks show recurring themes (red trunk, idle lanes, UI consistency). Assumption: local lanes have spare capacity.
  Done when: predicted asks sit as unlanded, expiring branches, and the hit rate against later real captures is reported.

- **Dress the whole terminal for a stranger's screenshot** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: wild. The user invests heavily in logo, README and site. Assumption: they want a real session to look as good, and shareable.
  Done when: one command exports the latest turn as a themed SVG with paths, emails and private task text redacted, saved locally.

Next question: Which lines did the user actually see as wrong (exact text, terminal, theme, Claude Code version), and what in capture would have recorded that automatically?

Next question: After a task is marked done, how does the user find out that it isn't fixed on their own screen, and how often has that happened?
