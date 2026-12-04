# Brainstorm — lens: straw-man ledger

- **Require a kill reason with a probe on every rejected approach** — FEATURE — value 5 — effort M — risk low — category: approach ledger
  Why: the Approach section lists "use what exists" and "do less", but nothing makes a rejected option prove it lost. Assumption: rejections today are prose.
  Done when: finishing an M/L brief fails if an Approach entry lacks `killed by: <probe> → <observed result>`, covered by a red-first test.

- **Accept only kill probes that really ran** — FEATURE — value 5 — effort M — risk med — category: proof
  Why: Sampo's rule is "proves its work with commands it really ran". A kill reason that merely says "too complex" is a vibe.
  Done when: a kill reason citing a command with no matching ledger run is rejected, and one with a recorded run and output hash is accepted.

- **Steelman each rejected option with a tool-less child** — FEATURE — value 4 — effort M — risk low — category: straw-man ledger
  Why: it reuses the cold-read machinery. A child sees only the brief and writes the strongest case for each loser, and the chooser must answer it in writing. Assumption: a cheap model is good enough to steelman.
  Done when: `sampo approach steelman T-x` prints one paragraph per rejected option, and an exam scenario whose key is the rejected option flips the choice.

- **Detect fake alternatives by overlap** — FEATURE — value 4 — effort S — risk low — category: ledger validity
  Why: the lens's failure mode is three approaches that differ only in name. Predicted file sets (`fm graph blast`) and mechanism tags can expose them.
  Done when: a scenario with three renamed copies of one approach scores as 1 distinct approach, and the ledger check fails below 2 distinct approaches on L tasks.

- **Test order invariance of the choice** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: a race rigged by first instinct shows up as position-1 bias. Assumption: no such metric exists on the exam scorecard.
  Done when: a metamorphic exam run shuffles approach order and reports the choice-stability rate and the position-1 pick rate, and `sampo exam scorecard` prints both.

- **Stop by marginal yield, not by a fixed list length** — PERFORMANCE — value 5 — effort M — risk med — category: depth governor
  Why: the user's rule is that an S task must not pay an L task's cost. Log whether each added reading or approach produced a new failure mode, and stop after two zero-yield additions.
  Done when: on the 27 exam scenarios, S-tier tokens fall at least 30% with held-out reading recall unchanged.

- **Add a falsifier line with a probe that runs before the first edit** — FEATURE — value 4 — effort M — risk med — category: falsification
  Why: "falsify" is half the request. A hook can block the first edit until the chosen approach's `what would prove me wrong` probe has a recorded run.
  Done when: an edit on an M/L task with no falsifier run is refused with one line saying why, and passes once the probe is logged.

- **Add a crossbreed step after the ledger** — FEATURE — value 4 — effort M — risk med — category: crossbreed
  Why: the request names crossbreeding explicitly. After pruning, the top two survivors plus the best feature of each loser form a hybrid candidate. That hybrid must be checked against the existing kill reasons.
  Done when: the brief carries `Hybrid:` or `Hybrid: none — <reason>`, and a new "crossbreed" exam kind scores it.

- **Score kill reasons by how often they are overturned** — FEATURE — value 4 — effort S — risk low — category: self-calibration
  Why: when a task swaps to an option the brief had rejected, that is a measured wrong kill. This is the data the depth tuning needs, and it flows into the self-modification lens.
  Done when: `sampo scorecard` shows the kill-reason overturn rate per tier, and a swap mid-task records which rejected option won.

- **Run the existence probe automatically before "use what exists" can be killed** — FEATURE — value 4 — effort S — risk low — category: exists exam
  Why: "exists" is an exam kind, and the cheapest way to lose is to kill the do-nothing option unsearched. Verbs, lib cards, skills and calling cards are all greppable.
  Done when: killing "use what exists" requires the search output attached, and an exam "exists" scenario fails if the search is skipped.

- **Wild: race the devil's twin** — FEATURE — value 4 — effort L — risk med — category: lanes
  Why: this extends `lane race/spike`. A cheap child gets only the rejected option in its own lane with a token cap. If it meets the done-when more cheaply, the kill reason was false. Assumption: this is affordable on L tasks only.
  Done when: for an L task, `sampo lane race --rejected` reports pass or fail and cost per rejected option, and a planted wrongly-killed option is caught.

- **Wild: a graveyard of kills with resurrection conditions** — FEATURE — value 4 — effort M — risk low — category: memory
  Why: the standing rule says no idea dies for ambition, and failed spikes go to not-yet.md with their blocker. Extend that to kill reasons: each is stored with the premise it rested on, and a later task proposing the same approach sees the kill and whether the premise has changed.
  Done when: `sampo approach graveyard <query>` returns the earlier kill and date, and flags it revivable when its named premise changed.

- **Wild: blind reading audit at close** — FEATURE — value 3 — effort M — risk low — category: ambiguity
  Why: a cold child sees only the user's words and the diff, and lists the readings it sees. A reading absent from the brief that the diff contradicts is flagged. This catches the ambiguity the brief missed, without the planner's anchoring.
  Done when: on an "ambiguous" exam scenario, the audit flags the unconsidered reading in at least the planted cases and stays silent on a single-reading control.

- **Wild: replay reopened tasks as under-thinking scenarios** — FEATURE — value 3 — effort M — risk low — category: exam growth
  Why: tasks reopened or failing first time after a single-approach brief are evidence that depth was too low. Turn each into an exam scenario, split train and held-out by id hash.
  Done when: a reopened task produces a scenario file with an answer key, and the exam count rises by one.

Next question: does anything measure how often the brief's chosen approach differs from what the diff finally did, and how would we know a wrong kill from a changed requirement?
Next question: which tier boundaries (S/M/L) were set by evidence rather than by feel, and can the exam data move them?
