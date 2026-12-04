# Brainstorm — lens: subagent tokens and rounds

- **Answer small asks inline instead of spawning** — PERFORMANCE — value 5 — effort S — risk low — category: spawn economy
  Why: every subagent starts at about 55k of context (62k system prompt and tool schemas) before its first read, and 44,395 subagent calls cost 2,437.7M input. A question that needs two or three reads costs more to spawn than to answer in the lead's warm cache. Assumption: the lead's marginal read is cheaper than a cold subagent for small asks.
  Done when: a fixture question under 3 expected reads is answered in the lead with no subagent spawn, and the logged input tokens for that ask fall by at least 50%.

- **Stop a fix round that closes no finding** — FIX — value 5 — effort S — risk low — category: round economy
  Why: 723 of 955 fix rounds were followed by another changes_asked, and 913 of 941 ran no test. Rounds repeat without converging.
  Done when: a task with an unchanged open-finding count after one fix round is escalated or filed as residue instead of starting a third round, shown by a test fixture.

- **Stop a subagent when its last reads add no new fact** — FEATURE — value 4 — effort S — risk low — category: subagent turns
  Why: each subagent turn re-reads its whole context, and Read, grep and sed outputs add 495M of re-read input. Repeated identical reads are rare (12 of 10,662), so the waste is turns that add nothing new, not duplicate reads.
  Done when: a scout with three consecutive reads that cite no new file or symbol returns its partial answer, and its turn count drops on a replayed scout run.

- **Truncate grep and sed output with continuation handles** — PERFORMANCE — value 4 — effort S — risk low — category: tool output
  Why: grep (106.7M) and sed (106.0M) outputs are re-read on every later turn. Returning a bounded hit window with a handle to fetch more keeps each turn small.
  Done when: a grep returning over 200 lines yields at most 200 lines plus a handle, and a follow-up call with that handle returns the next window.

- **Pin a minimal tool schema per subagent role** — PERFORMANCE — value 4 — effort S — risk low — category: prompt cache
  Why: the 62k prefix of system prompt and tool schemas is re-read on every call. A scout that never edits does not need the write tools, and a stable, role-specific prefix stays cache-hot.
  Done when: each role's serialized tool list is byte-identical across its calls in a session, and a scout's prefix is measurably smaller than a builder's.

- **Cap a subagent's return to a verdict and archive the rest** — PERFORMANCE — value 4 — effort S — risk low — category: result size
  Why: the subagent's final message lands in the lead's context and is re-read on every later lead turn. Long returns compound across the 3,360 lead turns in 24 h.
  Done when: a returned subagent message over 300 tokens is written to a file and replaced in the lead context by a verdict line with the file path.

- **Share a dead-end ledger across one lane's subagents** — FEATURE — value 4 — effort S — risk low — category: duplicate work
  Why: 1,868 refused commands in 323 sessions and 368 retried commands show agents repeating failed paths. A shared record of what was tried and failed lets the next subagent skip those paths.
  Done when: a second subagent in the same lane is given the first one's dead ends, and a fixture shows it skips a command the first one saw refused.

- **Resume a subagent from its last verified checkpoint** — FEATURE — value 4 — effort M — risk med — category: retry cost
  Why: a failed or timed-out subagent is currently restarted from zero, paying the 55k setup again. Reviews that time out into exceptions already show this cost (1,623 of 1,859 pilot reviews end in exceptions).
  Done when: a subagent killed after its third checkpoint restarts with the checkpointed notes and finishes with less total input than a cold restart in a replayed fixture.

- **Race a cheap answer against a mid-effort one, escalate on disagreement** — FEATURE — value 3 — effort M — risk med — category: model routing — wild
  Why: assumption: a Haiku answer that matches a Sonnet answer on the same question is the common case for scout work. Escalation then runs only on the disagreement cases.
  Done when: on a labelled set of 50 scout questions, the cheap-first route's agreement with the mid-effort answer is at least 90%, and spend on agreeing cases is at most a third of always-mid.

- **Auction fix-round tokens across findings in one task** — FEATURE — value 2 — effort L — risk high — category: budget allocation — wild
  Why: assumption: a task's fix budget is better spent on the highest-severity findings first, with each finding bidding its expected defect cost against its token cost. Today every finding gets the same round.
  Done when: in a replayed task with 6 findings under a fixed token cap, the auction allocates the cap to the top findings and the residue is filed as a task.

- **Start each subagent into the warmest shared prefix of its role** — PERFORMANCE — value 3 — effort L — risk med — category: cache routing — wild
  Why: assumption: subagents of the same role sharing a byte-identical prefix with the most recent one get cache hits that fresh spawns miss. Cache busts (747 in one session) show the prefix is often not reused.
  Done when: in a replayed session, the share of subagent input served from cache rises, and no subagent's prefix differs from its role template except in its task block.

- **Give each subagent a read manifest instead of open repo access** — CLEAN — value 3 — effort S — risk low — category: scope
  Why: subagents read what their brief names plus whatever they search for, and the reads of unrelated files grow each turn's context. A manifest of allowed reads makes the context's contents predictable.
  Done when: a subagent asked to read a file outside its manifest gets a refusal naming the manifest, and the logged read count per subagent drops on a replayed scout run.

Next question: Of the 44,395 subagent calls, what share ran a task that a plain lead turn could have answered in 3 reads, and does the ledger hold the read count per call to test that?
Next question: Which fix rounds stopped closing findings, and does the ledger record whether those findings were blocked on a missing test run, so the fixer's lack of a shell can be separated from the reviewer's findings?
