# Brainstorm — lens: one-shot quality at the builder

- **Hand the builder its callers and siblings before it edits** — FEATURE — value 5 — effort M — risk low — category: edge coverage
  Why: 921 rework findings are unswept siblings or callers, and the builder starts with only the brief's file list. The import graph can name every caller of each touched symbol and the sibling cases (other branches, other formats) before the first edit.
  Done when: on a replay of the 20 lanes that drew an unswept-sibling finding, the builder's first turn lists every caller and sibling, and that finding class falls to zero in the replay.

- **Build the builder report from the tool log, not from prose** — FIX — value 4 — effort M — risk low — category: report return
  Why: 381 builder reports never came back across 205 tasks, and close refusals say the report lacks its close fields. The harness already sees each command and its exit code, so it can write the report at turn end.
  Done when: a builder session that ends with no written report still yields a report row listing every command run and its exit code, and "builder has not returned" exceptions go to zero on replay.

- **Show a re-use inventory before any new helper is written** — FEATURE — value 4 — effort S — risk low — category: duplicate code
  Why: 443 round-2+ findings say a helper was re-implemented. A name and signature search over the repo, run before the builder writes a new function, puts the existing helper in front of it.
  Done when: on replay of the lanes that re-implemented a helper, the inventory names that helper in the builder's first turn.

- **Pre-mortem against the last 30 days of findings** — FEATURE — value 4 — effort S — risk low — category: review rounds
  Why: 17,344 round-2+ findings over 280 tasks recur by class and by footprint. Before committing, the builder names the three most likely findings for its footprint and answers each one in its diff or report.
  Done when: on replay, the share of lanes that reach a second changes_asked falls against the baseline of 34.6% one-shot.

- **Attach the commit history of each touched range to the brief** — FEATURE — value 4 — effort S — risk low — category: escapes
  Why: 163 escapes were defects in code an earlier task had already changed, and lesson injection made no measurable difference (33.7% vs 36.3%). The reason past authors wrote down lives in the commit messages on those exact lines, which the brief does not carry.
  Done when: a brief for a range with a prior fix includes that fix's message, and the escape count on the replay set drops.

- **Generate boundary inputs for every touched signature** — FEATURE — value 5 — effort M — risk low — category: edge coverage
  Why: edge is the largest round-2+ class at 3,301 findings. For each touched function, the harness generates empty, null, max-length, unicode and negative inputs, and the builder must test each one or name a waiver.
  Done when: on replay, edge findings per lane drop, and every generated input appears in a test or a named waiver.

- **Format the base before the first edit** — CLEAN — value 3 — effort S — risk low — category: diff noise
  Why: LOW findings make up 65% of all findings, and whitespace or docs churn in a builder's diff gives reviewers something to flag that is not behaviour. Running the repo's formatter on the base first keeps the diff to semantic change.
  Done when: on replay, builder commits contain no whitespace-only hunks.

- **Every builder commit passes its affected tests on its own** — FIX — value 4 — effort M — risk med — category: train red
  Why: 95 lane_train_red and 43 trunk_red_shape events show a lane that is green as a whole but red at a single commit, so a train cannot be bisected to its cause. A per-commit affected-test run makes each step independently green.
  Done when: on replay, every builder commit passes its affected test set when checked out alone.

- **Every behavioural claim in a report cites a test node id** — FIX — value 4 — effort M — risk med — category: untested claims
  Why: 740 round-2+ findings are untested claims, meaning the report asserted behaviour that no test covers. An uncited claim is returned to the builder in the same turn, before review.
  Done when: a report with an uncited claim is refused locally and corrected without a reviewer round.

- **Wild: Run a throwaway footprint spike before the real lane** — FEATURE — value 3 — effort M — risk med — category: brief completeness
  Why: the brief names files and misses some. A two-minute scout pass whose only output is the list of files it had to touch joins the footprint before the real lane starts; the scout's cost is small and the miss rate is measurable.
  Done when: on replay, the number of files a builder edits outside its brief falls, and the scout's output is logged per lane.

- **Wild: Tutor reads the plan, not the code** — FEATURE — value 3 — effort S — risk low — category: plan quality
  Why: a tool-less tutor model reads the brief and the builder's plan, never the diff, and names the one assumption most likely to be wrong. The tutor has no code to anchor on, so it can only challenge reasoning.
  Done when: on replay, plans flagged by the tutor show a higher changes_asked rate than unflagged plans, and the flag is logged for each lane.

- **Wild: Make the builder predict its own test failures before running them** — FEATURE — value 3 — effort S — risk low — category: self-knowledge
  Why: the builder states which tests it expects to fail before it runs them, and each surprise is scored. A surprise triggers a re-read of the brief before further edits, and the prediction error becomes a calibration signal for routing.
  Done when: each builder run logs its prediction and its surprise count, and a run with surprises above threshold re-reads the brief before its next edit.

Next question: What share of the 1,519 h of "no audit recorded" falls before a builder's first commit? The pack gives refusal counts without timestamps relative to first commit, so the share is unknown here.
Next question: Do the 381 unreturned builder reports end in a context-limit cutoff or a tool error? The answer decides whether the log-built report alone is enough or whether the builder needs a checkpoint.
