# Brainstorm — lens: simplicity

- **Give each setting one home and fail doctor on a second definition** — CLEAN — value 4 — effort S — risk low — category: config
  Why: the same knob is read and written from several modules and files, so a change to one copy silently misses the others (assumption: the pack's config and limit rows imply duplicates, not measured).
  Done when: a test fails if any config key is defined in two files or read by two modules, and `fm doctor` names the duplicate.

- **Delete settings nothing has read in 30 days** — CLEAN — value 3 — effort S — risk med — category: config
  Why: assumption: many keys were added for one-off runs and never read again; no read ledger exists today.
  Done when: `sampo doctor` lists settings with zero recorded reads in 30 days and prints a dry-run removal diff that deletes nothing until confirmed.

- **Cap the config at ten keys and derive everything else from the repo** — CLEAN — value 4 — effort M — risk med — category: config
  Why: the pack's "measure every hard-coded limit" row shows many limits; most could follow from manifests and history instead of being typed in (assumption).
  Done when: the loaded config has at most ten keys, and a test lists the derivation for every other value that replaced a typed one.

- **Budget the surface area with a hard ceiling on verbs, keys, states and hooks** — CLEAN — value 4 — effort S — risk low — category: complexity
  Why: the idea list alone has hundreds of rows that each add a state or a hook; growth has no brake (the pack's standing rules ask for net removal, but nothing counts surface).
  Done when: a build check fails when any count exceeds its ceiling, and adding one requires naming one removal in the same change.

- **Refuse in three parts: what happened, why, and the one command to fix it** — FIX — value 4 — effort S — risk low — category: messaging
  Why: refusal lines in the pack's logs say what was blocked but often leave the next step to the lead to work out.
  Done when: every refusal in the message corpus has all three parts, and the quoted command runs and clears the refusal on a fixture.

- **Give every alias an expiry date that doctor enforces** — CLEAN — value 3 — effort S — risk low — category: rename
  Why: the Foreman-to-Sampo rename keeps old names "working" with no end date, so every old name becomes permanent surface.
  Done when: an alias past its date makes `fm doctor` name it, and a dated removal task is filed automatically.

- **Show the Board as one sentence and one button, with detail behind a single toggle** — FEATURE — value 4 — effort S — risk low — category: board
  Why: the live Board shows nine numbered panels in the pack's screenshot; a newcomer has no first thing to read.
  Done when: the default view at 1280×800 shows one sentence and one action, the toggle reveals the rest, and before/after screenshots are attached.

- **Ship the core as one readable file a newcomer can audit in an hour** — FEATURE — value 3 — effort L — risk med — category: distribution — wild
  Why: wild; the install is a plugin tree of about 3,000 files under `plugin/`, while the core loop could fit in one file with optional modules loaded on demand.
  Done when: on a clean machine, `python3 -I sampo_core.py next` runs the next-action logic with no other file present.

- **Print a plain-English morning paragraph of what landed, held and waits on you** — FEATURE — value 2 — effort S — risk low — category: reporting — wild
  Why: wild; the lead currently reads logs by hand to answer "what happened", and the event journal already holds the facts.
  Done when: the paragraph names every landed and held lane, and the counts match the journal on a fixture day.

- **Add `sampo retire <verb>` that deletes a verb with its tests, aliases and doc lines** — CLEAN — value 3 — effort M — risk high — category: complexity — wild
  Why: wild; removing a feature is manual and leaves tests and docs behind, which the pack's "dead or replaced functionality" sweep has to find by hand.
  Done when: on a fixture repo, `sampo retire` produces one diff that removes the verb, its tests and its doc lines, and the suite passes on the result.

- **Make a verb with no session path or test fail the build** — CLEAN — value 3 — effort S — risk low — category: complexity — wild
  Why: wild; the standing rule that every capability must be called from a real path is only checked by a report, not by the build.
  Done when: adding a verb with no caller on a session path and no test makes the build fail with that verb's name.

Next question: Which of these ceilings would the user accept as a hard stop, and who sets the number when a new capability genuinely needs more surface?
Next question: Which settings and verbs have zero reads or calls in the last 30 days, and does the event journal already record enough to count them?
