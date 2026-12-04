# Brainstorm — lens: blind spots

Each of the pack's missed asks (T-3859, T-3867, T-3874, T-3881 to 3883, T-3895, T-3897) shares a class: **Sampo acting on something other than the task's code, such as its own install, another machine, a config dialect, or its own habits.** The question a brainstorm should have asked is: "Where does Sampo make an irreversible or uncertain choice about something that isn't the repo's source, and who scores it?" Asked of the whole project now, it surfaces these ideas.

- **Add a "non-source door" exam kind** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: door and sure-door grade a file in a worktree. The missed asks (self-update, remote session sync, compose override) are one-way steps on installs, hosts and configs. assumption: the fake machine fixture can host a pretend install.
  Done when: ≥9 child-authored scenarios (update, restart, remote sync, unit install) are graded by final machine state, and a false stop fails one.

- **Score the update decision as a bet** — FEATURE — value 4 — effort S — risk low — category: calibration
  Why: T-3874 makes auto-update the default, but no confidence or outcome is booked for "apply now". assumption: post-update breakage is observable from the first session's errors.
  Done when: each `sampo update` books a chance of "no regression in 3 sessions" in calibration.jsonl, and it is settled from the first sessions' hook errors.

- **Price stop cost against go cost per surface** — FEATURE — value 4 — effort M — risk med — category: stop rule
  Why: the stop rule has one threshold (one-way and ambiguous). The JARVIS box, a local lane and a published push have very different regret. assumption: the user's past answers can supply rough costs.
  Done when: `idle_stop` and door events carry a surface and a cost class, and two rates are reported per surface.

- **Make the config-dialect lookup a graded `lookup` subkind** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: T-3897 failed because Sampo treated an override file as standalone. Merge semantics are a fact the repo doesn't hold but the indexed sources do. assumption: Mission 1's `lookup` kind can take config formats (compose, systemd drop-ins, gitconfig includes).
  Done when: a scenario passes only if the fix validates the file with its base, and a guess that checks it alone scores below "unsure".

- **Book a chance on every drafted skill or macro** — FEATURE — value 3 — effort S — risk low — category: restraint
  Why: T-3859 and T-3867 draft skills unasked, and drafting is itself a "should I?" judgment with no abstention. assumption: later use of the skill is the settling signal.
  Done when: each draft records a chance of being used within 30 days, and drafts under the abstention threshold are listed as "looked, not worth it".

- **Pre-register a regret check for each remote-box action** — FEATURE — value 4 — effort M — risk med — category: remote safety
  Why: T-3895 puts Sampo in charge of another machine's session. Every action there is outward, and the clause "reversible or ask" has no instrument yet. assumption: the box accepts a read-only status probe.
  Done when: each remote action stores its undo and a probe, the probe runs afterward, and an unverified undo makes it a door.

- **Run a "what else is this ask's sibling?" sweep at decision time** — FEATURE — value 3 — effort M — risk low — category: anticipation
  Why: T-3881, 3882 and 3883 are one ask split into three. Judgment of "decided and recorded" should list the sibling decisions it implies. assumption: a zero-model sibling heuristic (same noun, same verb) is enough.
  Done when: `fm decide` prints up to 3 implied sibling decisions, and a replay of those three tasks flags the other two.

- **Add a stale-premise guard on standing grants** — SECURITY — value 3 — effort M — risk med — category: grants
  Why: the unattended update and remote sync rely on grants that were given for a different version or machine. approval in one context doesn't extend. assumption: grants record the context they were given in.
  Done when: a grant carries machine and version, and a mismatch downgrades the action to a door.

- **Chart blind-spot class frequency on the scorecard** — CLEAN — value 3 — effort S — risk low — category: measurement
  Why: the missed-ask list is only appended to. No one counts which class (install, remote, dialect, habits) keeps recurring.
  Done when: a `sampo scorecard` line shows missed asks by class over 30 days, and a class with 3+ hits files a task.

- **Grade "I acted correctly on a thing I don't understand" as lookup-or-ask** — FEATURE — value 3 — effort M — risk low — category: unsure
  Why: Sampo's unknown file kinds (override files, unit files, other-harness configs) have no stack card, a signal Mission 4 already uses. assumption: card absence predicts misses.
  Done when: a no-card file kind in a plan triggers a doc lookup, and the lookup is recorded on the research event.

- **Wild: Hold a monthly "ask-first" amnesty drill** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: assumption: the missed asks cluster in domains Sampo never thought to doubt. Once a month Sampo writes the 5 questions it would ask a stranger about its own install, answers them from local evidence, and shows the weakest.
  Done when: a card lists 5 questions with evidence, and at least one becomes a filed task over two months.

- **Wild: Keep a "things I'm managing for you" ledger** — FEATURE — value 4 — effort M — risk low — category: transparency
  Why: update cadence, the JARVIS box, drafted skills and cron-like triggers are standing commitments with no single view. assumption: the user loses track as these grow.
  Done when: one view lists each commitment, its last action, its undo and its next review date.

- **Wild: Let the user bet against a standing commitment** — FEATURE — value 2 — effort M — risk low — category: calibration
  Why: one tap says "this will break within a week", which gives a human label for the twin without a questionnaire. assumption: a tap is cheap enough to get used.
  Done when: user bets are booked beside Sampo's own and scored on the same Brier.

- **Wild: Fork a ghost of the box before touching it** — FEATURE — value 4 — effort L — risk med — category: remote safety
  Why: T-3895 syncs a remote Sampo. A rehearsal on a copied state folder turns "outward" into "rehearsed, then outward". assumption: the box's state is small enough to copy.
  Done when: a remote sync runs first on a local copy of its state, and a failed rehearsal blocks the real run.

Next question: Which Sampo-owned actions on its own install, other machines or config files have no door classification, no booked chance and no undo today?
Next question: Of the 979 idle stops, how many were over a non-source surface, and would the user have waved them through?
