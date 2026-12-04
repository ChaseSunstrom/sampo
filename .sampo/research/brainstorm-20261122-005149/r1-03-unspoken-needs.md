# Brainstorm — lens: unspoken needs

- **Publish the end-of-run receipt as one designed artifact** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: the mission says the lead sees only exceptions, and steers send user-only items and costly `fm decide`s to "the final report" with "options go on an artifact" — but nothing defines what that surface is, beyond the existing blocker sheet. The user publishes work-in-progress and shows the Board to others; this report is the one thing they read to trust a day of autonomy.
  Done when: every fully-automated run ends with one artifact holding five sections (landed, decisions + veto, cost vs baseline, trust line, user-only blockers) and a test asserts all five render.
- **Build the hand-baseline meter from the lead's own pre-automation sessions** — PERFORMANCE — value 5 — effort M — risk low — category: measurement
  Why: "incredibly fast and cheap" is currently a claim; the pack already measures hand cost per chore ("each is a tool call that re-reads ~180k context", 75 general-purpose agents a day) and a steer measures Claude cost offline from session logs. Answers the left-over hand-baseline question: mine archived pre-pipeline lead sessions for per-chore turns/tokens/seconds and score every automated chore against it.
  Done when: the receipt prints per-chore automated-vs-hand-baseline sourced from N+ archived sessions, and a fixture-log test proves the delta.
- **Close under unrelated trunk red, with a shadow re-verify on green** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: user's own words: the kalevala test "blocks the closes of T-3265 and T-3510". Unspoken: an unrelated red should not hold their wins hostage.
  Done when: a lane whose diff touches none of the red's files closes with a `landed-on-red` marker, and a test proves the marker triggers a shadow re-verify when trunk greens, filing a task on mismatch.
- **Give every costly autonomous decision a 24h veto window, then default-ratify** — FEATURE — value 5 — effort M — risk med — category: governance (wild)
  Why: wild — steers: costly decisions land in the final report, never interrupt mid-run, keep going. Unspoken: the user wants control *and* no ever-growing review queue; default-ratify resolves the tension.
  Done when: a costly decision stamps a deadline, `sampo veto ID` reverts inside the window, after it the decision logs ratified, and a test covers both paths.
- **Forecast each run's cost at launch and show the live burn against it** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: the user's asks all carry budgets ("21 s now", "101.6 Mtok", "81 of 485"). "Incredibly cheap" means knowing the cost before and during, not after; pairs with the hand-baseline meter above.
  Done when: a run starts with a turns/tokens/$ forecast from its chore mix, the Board shows burn vs forecast, and an over-forecast run is flagged at the end.
- **Surface the autonomy boundary: per-project threshold plus a near-miss log** — FEATURE — value 4 — effort M — risk med — category: governance
  Why: the mission routes exceptions to the lead, but the user's steers are all about drawing boundaries (protected core, outward actions, irreversible). Unspoken: they want to see the boundary they live under and the near-misses the pipeline swallowed, to tighten with evidence rather than discover it after a surprise.
  Done when: `sampo autonomy` prints the threshold and the last N near-misses with swallow reasons, and a test proves a 3-strike surfaces while a 2-strike logs as near-miss.
- **Put the mission's pillars live on the Board, not just the queue** — FEATURE — value 4 — effort M — risk low — category: visibility
  Why: the Board shows lanes and queue; after a big autonomous run the user's unspoken question is "did it do what I asked, or just drain the queue?" Their habit (coverage grids, DONE-WHEN exams) is goal state, not task count.
  Done when: a pillar panel computes per-pillar progress from task evidence and a test proves it updates when a pillar task closes.
- **Close tasks with the measured "saving N", not the filed one** — FIX — value 4 — effort M — risk low — category: honesty
  Why: the user files asks tagged "saving 1/2" (C49, C55–C63) and steers demand measurement over claiming ("Haiku scores never decide done"). Unspoken: they want their own predictions audited.
  Done when: `sampo task finish` compares the filed saving to the ledger's measured delta and prints the miss; a fake-ledger test proves the flag.
- **Publish a legible waiting artifact when parked on a usage limit** — FEATURE — value 3 — effort S — risk low — category: visibility
  Why: steers: wait out real usage limits and resume where stopped; "Work in progress is published, not held". Unspoken: a silent hang reads as a crash; a published "what's queued, first on resume" keeps trust.
  Done when: entering the wait state publishes/updates an artifact with queue head, resume plan and timer; a test asserts it during a simulated limit.
- **Quote the user's own words in every automated follow-up** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: the dropped-asks list shows misread asks ("made by mistake", "already met on trunk"). Unspoken: when the system files from their words, they want the verbatim original to verify intent.
  Done when: auto-captured tasks carry a verbatim `from:` quote, `sampo task show` prints it, and a fixture test proves the quote round-trips.
- **Run the user's shadow over the draft receipt before the run ends** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: wild — a local "user twin" reads the draft report against the steers and complaint history and pre-flags what the user would veto or misread. Unspoken: they want zero *surprises* in the report, not just zero interruptions.
  Done when: a shadow pass over a fixture report flags a known-veto case (e.g., a protected-core change) before the user sees it.
- **Add a one-line run-lamp to the statusline: state, live cost, next user-thing** — FEATURE — value 3 — effort S — risk low — category: wild
  Why: wild — the user glances (their asks are one-liners with inline measurements) and the Board isn't always open. Unspoken: an unattended run should be glanceable from anywhere, no tool call.
  Done when: the statusline prints run state, cost vs forecast and the next user-facing item, and a test asserts it updates on a land event.
- **Time-machine replay of a finished run, branchable at any decision** — FEATURE — value 4 — effort L — risk med — category: wild
  Why: wild — with the lead gone, trust must be inspectable; their habit is evidence, cassettes and replay of old fix fixtures. A report is a summary; they'll want to step through the moments that mattered and branch.
  Done when: `sampo replay RUN` steps the event ledger with per-event cost and context, and branching from a decision point spawns a shadow run.

Next question: how often will the user actually open the receipt, and what single number do they look at first — so the receipt leads with it and the run-lamp mirrors it?
Next question: in past sessions, which autonomous decisions did the user reverse — so the veto window length and the shadow user's veto model tune to a real veto rate?
