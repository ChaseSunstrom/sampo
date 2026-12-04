# Brainstorm — lens: unspoken needs

- **Score every card by the user's own KPIs, not call counts** — FEATURE — value 5 — effort M — risk low — category: measurement
  Why: the user keeps asking for fewer fix rounds, fewer merge conflicts and fewer agent turns. Their "exists ≠ used ≠ effective" is really a demand for outcome numbers, and no ledger exists yet.
  Done when: `sampo card scoreboard` lists each card with the per-task delta in fix-round rate, lane-conflict count and turns versus tasks that didn't use it. Cards with fewer than N tasks show "unproven".

- **Promote hot cards to named MCP tools** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: models choose tools by name, and a `card_call` indirection loses to Read or Grep. `sampo mcp` has no card tools at all, and the earlier ideas only offered two meta-tools.
  Done when: the 5 most-called cards appear as individual MCP tools (e.g. `py_callers`) and the rest stay behind `card_find`/`card_run`. The set is regenerated from the ledger, and a Claude session calls one in a recorded run.

- **Add a plan-time card gap check** — FEATURE — value 4 — effort M — risk low — category: initiative
  Why: the 92 card requests are ranked by age or by misses, not by what's queued. The open-work list shows what's coming (red-trunk fixes, registry edits, docs caps).
  Done when: before a lane starts, a brief-reading child lists the cards that would help. Missing ones are filed as requests ranked by the position of the task that needs them, and the first one ships before that task is built.

- **Autopsy every offered-but-not-called card** — FEATURE — value 4 — effort M — risk low — category: reach
  Why: "actually have them be used" needs the reason a card was skipped, not only that it was. Without it every fix is a guess.
  Done when: each offer with no call is classified from the following turns (not noticed, wrong card, inputs unfillable, hand path was cheaper, result distrusted), and the counts appear per card in `sampo doctor`.

- **Give each local model a driving licence** — FEATURE — value 4 — effort S — risk low — category: local models
  Why: the user wants cards "local models can also use". Card behaviour is model-specific, and model tables already go stale (T-1477).
  Done when: a new or changed local model id triggers a fixed set of scenarios. The result is a stored licence naming which card kinds it may drive unattended, and routing reads it.

- **Add a brokered fetch phase for jailed cards** — FEATURE — value 4 — effort M — risk med — category: capability
  Why: cards run with no sockets and a confined filesystem, so none can read CI logs, `gh` output, `pacman -Q` or `cargo metadata`. The macOS-red and trunk-red asks need exactly these.
  Done when: a card declares an allowlisted read-only host command. The host runs it outside the jail and passes the bytes in, and a CI-log-reader card passes its tests on a recorded log.

- **Put every user-only blocker on one sheet** — FEATURE — value 4 — effort S — risk low — category: unblock
  Why: T-0325 needs a sudo `pacman` install, T-0335 through T-0337 wait on other harnesses, and T-1366 is blocked too. Nothing batches what only the user can do.
  Done when: `sampo next` ends with one block listing each blocker, the exact copy-paste command and the task it unlocks. An environment card probes whether it's already satisfied.

- **Taint-track card requests** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: requests come from agent turns, 53 were proposed by a local writer, and the pack shows an attacker-chosen URL filed as a source (T-5560). Request text is untrusted input to a code generator.
  Done when: each request carries a provenance flag. A request derived from tool output or fetched text can't auto-admit without a cold review, and a test injects a hostile request and sees it held.

- **Start the card programme when the kith session goes idle** — FEATURE — value 3 — effort S — risk low — category: scheduling
  Why: the user said the kith session must finish its own work first. A stated condition shouldn't depend on someone remembering it.
  Done when: the card work is queued with a start-when trigger on that session's idle or finish signal and starts without a prompt. `sampo doctor` shows it as waiting and on what. (assumption: a session-idle signal is readable.)

- **Strip project data from exported cards** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: tests.json fixtures and examples come from the user's real code, and the registry and exchange ideas would ship them.
  Done when: an export drops or replaces paths, names and fixture contents. A scan of the output finds none of a planted project marker, and the card's tests still pass on synthetic fixtures.

- **Wild: dress-rehearse cards on clones of your other projects** — FEATURE — value 4 — effort M — risk low — category: rollout
  Why: assumption: the user runs many projects, since the performance ask covers "every project Sampo runs in". Cards proven only on Sampo's repo will break elsewhere.
  Done when: nightly, each stock card runs read-only on a throwaway clone of each other project and the results go to one page of pass, `environment` or fail, before any card is switched on there.

- **Wild: make preference cards from the user's repeated corrections** — FEATURE — value 4 — effort M — risk med — category: personalisation
  Why: the user's steers are mostly corrections of taste and process. Steer checks exist, but nothing turns "I always rewrite it like this" into a callable, tested card.
  Done when: a correction repeated three times drafts a card with a test built from the before/after pair. The user approves it once, and the next session offers it unprompted.

- **Wild: hand off between lanes with verified fact receipts** — FEATURE — value 3 — effort M — risk med — category: lanes
  Why: briefs pass prose between lanes, and the pack shows stale or false claims causing rework (stale affected runs, scope drift).
  Done when: a lane that finishes leaves typed, hash-stamped fact-card outputs (blast radius, owned files). The next lane's brief carries them, and a stale receipt is rejected at brief time.

- **Wild: stop the card factory when returns diminish** — FEATURE — value 3 — effort M — risk med — category: growth
  Why: usage limits are lifted, so unchecked bulk authoring will spend heavily. The user wants a "crap ton" but also lower cost.
  Done when: a factory run tracks accepted cards per dollar and the admitted cards' later call rate. It halts on a falling curve or a ceiling, and writes a report listing the admitted and rejected counts.

Next question: What does the user already do by hand every day, from the outside, that no transcript shows, and would a card for it still count as "used" by Sampo's own measure?
Next question: When two cards claim the same job, who decides, and does the user ever see the choice?
