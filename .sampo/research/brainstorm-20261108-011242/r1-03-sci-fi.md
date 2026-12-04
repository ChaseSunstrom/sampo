# Brainstorm — lens: sci-fi

- **Persist a decision tree per non-trivial task** — FEATURE — value 4 — effort M — risk low — category: thinking
  Why: assumption: today's Approach section is prose, so a rejected option can't be checked or reused. A tree file gives the 2030 planner's shape in a slice buildable now. Nodes are readings, approaches and failure modes. Each has a status (open, kept or pruned) and a kill reason with a probe result.
  Done when: `sampo think show T-x` prints the tree, and `fm check` fails if any pruned node lacks a probe result.

- **Prune with cheap probes before any lane race** — FEATURE — value 5 — effort M — risk low — category: thinking
  Why: the race, pick and spike verbs exist, but a lane is expensive. A probe (grep, import check, a 10-second test, a dry run) kills most candidates first. Only survivors get lanes.
  Done when: on the "exists" exam scenarios, the existing tool is found by a probe with zero lanes spawned, and tokens per verified result drop against the current arm.

- **Stop on marginal novelty** — FEATURE — value 5 — effort M — risk med — category: depth governor
  Why: the S-task-must-not-pay-L-cost rule is currently only a tier label. After each reading or approach, count new failure modes and new touched files. Two consecutive additions that add neither end the search. assumption: a lexical or embedding distance is enough to count "new".
  Done when: S tasks average fewer thinking tokens, and readings recall on the 27 exam scenarios is unchanged.

- **Escalate depth mid-flight on a probe surprise** — FEATURE — value 4 — effort M — risk med — category: tiering
  Why: tiering is fixed at intake, but real size is learned during probing. If blast radius, an unexpectedly red test, or a second reading touching different files shows up, an S task upgrades to L depth automatically and records why.
  Done when: a planted-surprise S scenario escalates and a plain S scenario does not.

- **Collapse readings that yield the same plan** — FEATURE — value 4 — effort S — risk low — category: anti-ritual
  Why: the inversion lens warns about lists that all read alike. Two readings only count as distinct if their plans differ in files touched or in the test that proves them. Duplicates merge, and the exam credits only distinct-effect readings.
  Done when: a padded list of 6 near-identical readings scores the same as the 2 distinct ones.

- **Run a tool-less falsifier child on the chosen design** — FEATURE — value 4 — effort M — risk low — category: falsification
  Why: the request says "falsify". The child sees only the brief and the chosen approach, on a different model than the planner, and must emit a concrete counterexample. A FAIL counts only if it quotes the flawed step, in line with the cold-read rule.
  Done when: designs with a planted flaw are caught at or above a set rate, and clean designs raise no quoted-step false alarms.

- **Crossbreed the surviving candidates** — FEATURE — value 3 — effort M — risk med — category: crossbreed
  Why: the request says "crossbreed", yet pick chooses a single winner. After a race, a merge lane combines the winner's structure with the runner-up's better test or edge handling, then competes against both parents.
  Done when: on a scenario where no single candidate passes the key but the hybrid does, the hybrid is produced and passes.

- **Meter the first-instinct rig** — FIX — value 3 — effort S — risk low — category: observability
  Why: assumption: races are often won by whichever approach was written first. Log the order each approach was written. If the first-written approach wins more than about 85% of races over 30 tasks, flag the race as not exploring.
  Done when: the scorecard shows a first-instinct win rate, and a planted rigged race trips the flag.

- **Fit a depth-cost knee per tier from history** — FEATURE — value 4 — effort M — risk med — category: self-tuning
  Why: depth limits are hand-set constants. Record thinking tokens, new failure modes found, and whether the outcome survived. Fit the knee per tier and let the scorecard propose a new limit, which a gated task applies.
  Done when: `sampo scorecard` prints a per-tier knee, and a proposed limit is applied only through the replay gate.

- **Seed failure modes from the file's own fix history** — FEATURE — value 3 — effort S — risk low — category: unknown-unknowns
  Why: model-listed failure modes tend to be generic. `fm graph blast` plus the git log of earlier FIX commits on the same files gives concrete seeds ("last three bugs here were X").
  Done when: the failure-mode list for a task cites at least one past fix when one exists.

- **Wild: start new tasks from the nearest closed tree** — FEATURE — value 4 — effort L — risk med — category: memory
  Why: this is the "planner that holds the whole tree" worked back to now. A new task retrieves the nearest closed tree and starts with its nodes pre-pruned ("last time P killed approach X"). It must re-verify each premise before relying on it.
  Done when: a second, similar task skips a probe its predecessor already ran and still passes.

- **Wild: fork candidate lanes copy-on-write in under two seconds** — PERFORMANCE — value 4 — effort L — risk med — category: lanes
  Why: parallel universes only pay off if forking is nearly free. Reflink snapshots on btrfs or XFS, falling back to a worktree, would let a planner try four candidates and kill the losers by probe at 30 seconds.
  Done when: a four-lane race starts in under 2 seconds on a multi-GB repo.

- **Wild: back-test the thinking procedure on closed FIX tasks** — FEATURE — value 4 — effort L — risk low — category: exam
  Why: the exam uses synthetic scenarios, but 2400 closed tasks hold real outcomes. Rerun the procedure with only the information available at intake and score whether it surfaces the eventual root cause as a reading or failure mode. This fits the standing rule against self-authored signals.
  Done when: a 20-task back-test reports recall alongside the cost per surfaced root cause.

- **Wild: have an adversarial twin argue each rejected option** — FEATURE — value 3 — effort M — risk med — category: straw-man ledger
  Why: the ledger lens says a rejected option needs its strongest version before it is killed. A twin writes that case under an equal token budget. A blind judge scores both without knowing which was first, and a kill reason stands only if it survives.
  Done when: approach lists with a planted unjustified rejection get flagged, and justified rejections pass.

Next question: What share of the 27 exam scenarios reward breadth of readings rather than finding the one right approach, and does that skew depth tuning toward padding?
Next question: When a probe prunes an approach wrongly, how does Sampo ever find out, given the pruned branch never runs?
