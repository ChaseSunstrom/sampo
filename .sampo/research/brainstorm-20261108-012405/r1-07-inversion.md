# Brainstorm — lens: inversion

Lens: inversion. I read "goal to finish" backwards: start from the finished state, from what would make a tower look done without being done, and from what to remove. Everything here is assumption-based unless the Why line cites the pack.

- **Chain the plan backwards from DONE-WHEN** — FEATURE — value 5 — effort M — risk low — category: planning
  Why: the pack says the aspect must turn a vague goal into an ordered plan and know when it is done. Planning forward from the goal invites the "merely stopped" outcome.
  Done when: for a fixture goal, each plan step lists the precondition it satisfies, and a step with no downstream consumer is flagged.

- **Write the never-finishes list before the plan** — FEATURE — value 4 — effort S — risk low — category: done-detection
  Why: assumption: "looks done but isn't" has a few recurring shapes (unwired verb, unmerged lane, unshipped code). The pack shows several, e.g. the live server running stale code and merged work that never shipped.
  Done when: each tower plan carries an "anti-done" section whose items each map to an automatic check, and `sampo genesis check` fails if one has no check.

- **Label every tower stop as done or stopped** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: the 2026-11-08 steer (the 5-hour window is gone) shows that stops caused by caps and holds are easy to mistake for completion.
  Done when: the scorecard prints "done N / stopped M" with a reason class per stop (cap, hold, crash, timeout, filed-nothing), and a stopped tower never counts as climbed.

- **Make done decay: re-check closed goals on the hourly tick** — RELIABILITY (FIX) — value 4 — effort M — risk med — category: reliability
  Why: the user kept finding "done" things not live, such as the live page server, the skill that landed late, and the unshipped merges. Assumption: a closed goal's DONE-WHEN is runnable.
  Done when: a goal whose check goes red after close reopens as a task that cites the check, and a test shows a planted regression reopening it.

- **Report absences in the morning card** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: assumption: the user can't see silence. Unattended runs that did nothing look the same as runs that did nothing correctly (the "session that files nothing failed" commit).
  Done when: the card lists planned steps that did not run, each with a cause, and an empty list is printed as "nothing skipped".

- **Rebuild plan state from the world and diff it against the checkpoint** — FIX — value 4 — effort M — risk low — category: reliability
  Why: crash and compaction are named in the aspect. A checkpoint can lie after a hand close (the pack reports 22 "unmerged" lanes, most of them actually merged).
  Done when: on resume, the plan state is recomputed from git and task files, and any disagreement with the stored checkpoint is printed and the world wins.

- **Add a subtraction gate to "finished"** — FEATURE — value 3 — effort M — risk med — category: simplicity
  Why: the user pushes lean context and dropping the Foreman name; the Ideas list shows heavy accretion. Assumption: best-in-class includes less.
  Done when: a tower can close only after a pass that lists candidates for removal with measured use, and the pass may truthfully end with "none".

- **Seal a pre-mortem per Seed and score it at close** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: assumption: there is no record of how each generation was expected to fail, so surprises are not measurable.
  Done when: the Seed has a one-line "most likely failure", and the close report says hit, miss, or a new failure mode.

- **Generate the "what finished means" page from the ledger** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: the README work (T-3867-era readme-visuals) and the site-follows-Genesis rule suggest the user wants the done-state visible.
  Done when: a page lists each tower's done-when clauses with green/red/unproven status and the commit that last changed each.

- **Let the user veto "done" with one tap** — FEATURE — value 3 — effort S — risk low — category: devices
  Why: a standing rule says never block the user, so a veto must be optional and non-blocking. Assumption: a phone notification can carry a yes/no.
  Done when: a done notice has a "not done" action that reopens the goal with the user's one-line reason attached as a steer.

- **Wild: run an un-done twin that is paid per proven hole** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: wild; the standing rule prefers signals Sampo didn't author. A tool-less or different-model child tries to show the finished tower is incomplete, and only a runnable counterexample counts.
  Done when: a twin's reproduced hole files a task, and one planted incompleteness is found in an exam fixture.

- **Wild: write the release notes first and build to match** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: wild; the finished-state text becomes the contract. A cold reader later checks each claim against the repo.
  Done when: each claim in the pre-written notes has a verifier command, and the final diff reports how many claims held.

- **Wild: replay a finished tower backwards to find steps it never needed** — PERFORMANCE — value 3 — effort L — risk low — category: simplicity
  Why: wild; use the ledger from done back to goal and drop each step in turn to see whether the end state still holds. This prunes future plans and cuts spend under the 4-session round cap.
  Done when: a report names steps whose removal changed no done-check, and at least one planned step on a fixture is retired as a result.

- **Make the plan the only durable memory and the context disposable** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: cache reads are about 70% of tokens and compaction is a named hazard. A session started from just the plan file, the last diff and the done-when should be able to continue.
  Done when: a session killed mid-step restarts from those three inputs only and completes the step in a fixture.

Next question: what share of tower stops in the last month were caps, holds or timeouts, and did any get reported as progress?
Next question: which done-when clauses today cannot be checked by a command, and what would make each runnable?
