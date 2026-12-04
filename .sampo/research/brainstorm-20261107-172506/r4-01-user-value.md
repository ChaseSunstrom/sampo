# Brainstorm — lens: user value

- **Resolve the user's own references before acting** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: the latest ask is "how come you never did that either?", with a referent that only exists in the previous turn. The user also says "the pane", "the Board", "moons" and "the classifier model". Assumption: intake has no step that maps deixis and house vocabulary to concrete entities.
  Done when: on 20 recorded terse asks with a known referent, intake states the resolved referent in one line, at least 90% are correct, and it asks instead of guessing when the top two candidates are within a set margin.

- **Watch deferred tasks' unblock conditions** — FEATURE — value 4 — effort M — risk low — category: backlog
  Why: about 30 tasks are deferred with text like "later: needs evidence…", "needs a safe channel", "needs cases". The Genesis rule says every Seed retries items a new capability may unblock, but nothing checks it. Embed each blocker clause and match it against every newly shipped capability and bench result.
  Done when: shipping a capability that satisfies a seeded blocker (for example, the bench cases that T-0866 and T-0867 wait on) re-queues that task with the matching line quoted, in a test.

- **Seal a forecast at intake and score it at close** — FEATURE — value 4 — effort M — risk low — category: trust
  Why: the user only learns about a miss after it happens. Before work starts, kNN over closed briefs predicts wall time, frontier tokens, files touched and the odds of a re-ask. The user sees an honest ETA, and the close prints forecast against actual. Assumption: closed briefs have usable duration and token fields.
  Done when: every task has a sealed forecast, `sampo doctor` shows a calibration curve, and a forecast built from fewer than 5 neighbours is labelled low-confidence.

- **Inject the one relevant lesson at the edit site** — FEATURE — value 4 — effort M — risk low — category: context
  Why: the per-turn packer is a budgeted pile. A PreToolUse hook could instead surface the single steer or lesson tied to the exact file or command about to be touched, read from a neighbour table precomputed at write time, so the hook makes zero model calls.
  Done when: editing a file that has a linked lesson yields that lesson in under 20 ms in `bench_hooks`, with no embedder call in the hook path.

- **Stamp cached answers with dependency hashes** — PERFORMANCE — value 4 — effort M — risk med — category: cache
  Why: a bare semantic cache can replay a stale answer. Store each answer with the content hashes of the files and notes it relied on, and show "still true" only while they are unchanged. A repeated question then costs zero frontier tokens, and a hit is never wrong silently.
  Done when: a cached answer is served after an unrelated edit and refused (and recomputed) after an edit to a file it cites.

- **Scale Ward strictness by a model's measured reliability** — SECURITY — value 4 — effort S — risk low — category: Ward
  Why: Smith runs small local models that call commands, and their tool-call error rates differ a lot. Assumption: the Ward applies one profile to all of them. Tie the profile to each model's exam score, so weaker models get a stricter allowlist and approval for writes.
  Done when: with a model scored below a threshold, a command the Ward permits for a frontier model is held for confirmation, shown by a profile-comparison test.

- **Rotate subsumed, never-failing tests out of the per-lane gate** — PERFORMANCE — value 4 — effort M — risk med — category: CPU
  Why: about 416 test modules run, forked fm calls are 48% of suite CPU, and the goal is 10% CPU at 100 agents. Function-keyed read sets already exist. A test whose read set is covered by others and that has never failed moves to a nightly sweep, and any hit pulls it back.
  Done when: the per-lane gate's CPU-seconds fall by a set percentage on a replay of 20 past lanes, and a planted regression in a rotated test is still caught by the nightly sweep.

- **Order the queue by what is most likely to expose a wrong assumption** — FEATURE — value 3 — effort S — risk low — category: queue
  Why: the drive follows open work, but a task with wide-ranging wrong assumptions costs more the later it fails. Rank by predicted risk-to-learn (novel area, low neighbour overlap, past re-asks) so surprises come first.
  Done when: on a replayed queue, tasks that later needed rework are reached earlier than under FIFO, measured on 30 closed tasks.

- **Turn local-draft disagreement into one clarifying question** — FEATURE — value 3 — effort M — risk med — category: intake
  Why: three cheap local plans that diverge show where the ask is ambiguous. Ask the user exactly one question, only when the answer would change files touched or the approach, and otherwise proceed silently.
  Done when: on planted ambiguous asks Sampo asks one question naming the diverging axis, and on clear asks it asks none.

- **Keep an accepted/rejected exemplar bank for UI** — FEATURE — value 3 — effort M — risk low — category: UI QA
  Why: the user caught an empty grid slot beside TESTS themselves. Store screenshots the user accepted or flagged, embedded as positives and negatives. A new render is compared against its nearest accepted exemplar and nearest rejected one, in addition to the deterministic layout lint.
  Done when: replaying the TESTS-gap render flags it as nearest to a rejected exemplar, and an unchanged accepted panel does not flag.

- **Bisect UI regressions across screenshot history** — FEATURE — value 3 — effort M — risk low — category: UI QA — wild
  Why: assumption: renders can be captured per commit. A command finds the first commit where a panel's layout stopped matching its nearest accepted exemplar and names it.
  Done when: given a seeded layout break, it returns the introducing commit within log2(N) renders.

- **Run blocked commands in a sandbox and show the damage prevented** — SECURITY — value 3 — effort L — risk high — category: trust — wild
  Why: "saved you X" is only a claim today. Run a Ward-blocked command in a throwaway clone and show what it would have changed, so the block is visible evidence rather than an assertion.
  Done when: a blocked destructive command produces a one-screen diff from the clone and the real tree is byte-identical afterwards.

- **Let the user hand over a time-boxed "away bid"** — FEATURE — value 3 — effort M — risk med — category: unattended — wild
  Why: the user wants quality without being present. `/away 3h` plans spend from the queue and the forecast, runs it, and on return shows planned against done with each divergence explained.
  Done when: after a simulated 3 h window, the return card lists planned versus completed tasks and the stated reason for each gap.

Next question: Which ask classes can be answered entirely by local retrieval and a local model today, at what measured quality, so the first frontier-token saving is proven rather than assumed?
Next question: For each of the 40-plus standing steers, which has a pre-close check that has actually fired, and which are purely prose that nothing enforces?
