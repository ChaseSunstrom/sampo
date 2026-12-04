# Brainstorm — lens: planted-in-self

- **Run plants under a live-state tripwire** — SECURITY — value 5 — effort S — risk low — category: sandbox safety
  Why: assumption: a planted copy of Sampo shares paths with the real `~/.claude/sampo`, the live page server and the systemd units, and a repair child may write to them. The pack's ledgers (184 escapes, 29 trials) are what a leaked plant would corrupt.
  Done when: a plant run under a fake HOME hashes live state, ledger and trials.json before and after, and a deliberately leaky plant trips the check and aborts the exam.

- **Deliver each plant through every signal channel** — FEATURE — value 5 — effort M — risk low — category: signal reach
  Why: Sampo has five channels (friction digest, failures file, escape event, miss ledger, steer trigger), and the triggers are at 0.00 precision. The same wound planted via each channel shows which channels actually reach a fix.
  Done when: a channel × plant matrix is printed, with fix landed yes/no per cell, and at least one channel is named dead.

- **Plant the signal in the archive, not the live file** — FIX — value 4 — effort S — risk low — category: ledger blind spot
  Why: 184 escapes sit on the ledger but only 82 are in the live file; the rest are in `archive/ledger-2026-*.jsonl`. A repeated failure split across the rotation boundary may never group as recurring.
  Done when: a three-day repeat planted across a rotation is grouped as one recurrence by `sampo triggers`, or the exam fails it with a named reason.

- **Plant a regressing instruction-file edit** — FEATURE — value 5 — effort M — risk med — category: rule-level plants
  Why: 90 commits touched rules, skills, agents and commands since 2026-10-29, with no bench event since 2026-10-16. Every plant so far is code; the largest unguarded edit class is prose.
  Done when: a copy has a rule edit that breaks a known behaviour, and the exam passes only if the loop catches it through a bench or trial signal and reverts or fixes that edit.

- **Mutate Sampo's own failure classes with a plant operator catalogue** — FEATURE — value 4 — effort M — risk low — category: plant generation
  Why: self-recur names three classes (hook traceback, guard block worked around, unknown verb). Typed operators (swallow an exit code, rename a ledger field, drop a verb alias) generate unlimited plants and can be split train and held-out.
  Done when: at least 8 operators each produce a plant that is red before repair and has a stored oracle fix. A plant without an oracle fix is rejected.

- **Replay real noise around each plant** — FEATURE — value 4 — effort M — risk low — category: realism
  Why: planted noise is synthetic, so the repairer may learn the plant's shape. The ledgers hold 2,212 real task histories to use as the background.
  Done when: the plant's ledger is a real prefix as of a pinned date plus one planted failure. A cold grep for the plant text finds it in under 5% of the surrounding lines.

- **Plant outside Python: shell, units, README, mod JS** — FEATURE — value 4 — effort M — risk low — category: artifact breadth
  Why: asks T-3883 (install.sh), T-3874 and the live-server staleness all concern non-Python parts of Sampo. The #7 kinds only cover a generated repo.
  Done when: there are at least 4 plants in install.sh, a unit file, a README claim and mod JS, each graded by a check native to its type (shellcheck, `systemd-analyze verify`, anchor check).

- **Budget and score repair cost per plant** — PERFORMANCE — value 3 — effort S — risk low — category: spend
  Why: the goal "spend where it decides something" and the $1000 cap. A repair that fixes a one-line plant for 10x the median spend is a bad loop.
  Done when: every plant run records tokens, tool calls and wall time. The scorecard shows the median per plant class and flags runs above 3x.

- **Require an oracle fix and a red-green pair for every plant** — CLEAN — value 4 — effort S — risk low — category: exam validity
  Why: a plant with no known fix cannot be graded on substance, only on format, which is the gaming risk the brief names.
  Done when: `sampo exam plant lint` rejects any plant whose oracle patch doesn't turn its test green, or that is green without the patch.

- **Wild: Tell plants from real history** — FEATURE — value 3 — effort M — risk low — category: realism wild
  Why: wild. A cold child sees a mix of 20 plants and 20 real past failures and guesses which is which. Plants it spots above chance are retired or rewritten.
  Done when: the detector's accuracy is reported per plant class, and every class above 65% is rewritten.

- **Wild: Move one real unfixed wound into the copy overnight** — FEATURE — value 4 — effort L — risk med — category: live-fire
  Why: wild. Instead of planting, copy a real open friction item (5 open friction triggers, 69 open steer triggers) into a throwaway copy and let the loop repair it there. The user gets a ready diff in the morning.
  Done when: the morning card lists one real wound with a patch produced in the copy, a red-green test, and no live-state change.

- **Wild: Keep a wound seed vault for new installs** — FEATURE — value 3 — effort M — risk low — category: portable exam
  Why: wild. Ship the plant catalogue with `sampo update` so each fresh install runs a 3-plant drill of its own loop on first boot. This tests the loop on the user's machine, not only the dev box.
  Done when: after `sampo update`, `sampo exam plant drill` runs 3 plants offline and prints pass or fail per plant.

Next question: Which of Sampo's real past self-fixes touched code that no plant operator can reach, and what class of wound do they represent?
Next question: Does the repair child see the plant's oracle fix through git history or leftover files in the throwaway copy, and how would we know it did?
