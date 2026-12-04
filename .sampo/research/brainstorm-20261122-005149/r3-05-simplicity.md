# Brainstorm — lens: simplicity

Lens: simplicity — the gap says the lead spends its turns on ~10 chore types, each a tool call re-reading ~180k context. The simplest answer isn't "add a smarter pipeline"; it's "delete the actor that has to do the chore, and delete the context that makes every call expensive." The pack already shows the direction (event bus, headless run, compact views, risk-scaled ceremony). I'll go past them toward one state, one verb, one default.

- **Delete the lead from the chore loop; the lead becomes a one-line exception inbox** — FEATURE — value 5 — effort M — risk med — category: core loop
  Why: the gap is literally a list of lead tool calls (read reports, prep reviewers, send fixes, accept, poll lands, close, re-brief, capture). Each is a turn. The pillars say "ask nothing mid-run; user-only things go to the final report" — so nothing the lead does is user-unique. The simplest system has no lead in the loop at all.
  Done when: a full task (plan→build→review→fix→accept→land→close) runs with the lead session making zero tool calls; verified by a "no-lead" trace check.

- **One default: `sampo run --auto` is the only lead path** — CLEAN — value 5 — effort M — risk low — category: surface
  Why: The pack shows `sampo run`, `samo autopilot`, daemon, watchdog — four ways to run it. Simplicity says one entry. The user asked "don't call tools or do anything" — that's one verb, not four.
  Done when: the other lead-path verbs are gone or alias to `run --auto`; a newcomer's first command is the correct one by default.

- **Collapse the ~180k lead context to one compact state token** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: Every chore tool call re-reads ~180k. The root of the cost is context, not the chore. The pack already has compact views and one-line startup lines for subagents; the lead itself is the biggest re-reader.
  Done when: a lead turn's re-read is measured at a fraction of today's, with no capability lost (the "no-lead" drill still passes).

- **Risk-scaled ceremony: one compiled pipeline graph, not a ladder of toggles** — FEATURE — value 5 — effort L — risk med — category: process
  Why: The pack has `--round-first`, `--pace`, autonomy dials, per-stage toggles, ceremony profiles (T-1266). That's a ladder. The user's "why isn't there a faster way for the simple case" (2026-11-22) is the evidence. One graph per task kind, chosen by risk, beats many knobs.
  Done when: a low-risk task takes the shortest safe path with no user setting it; the ladder toggles are gone.

- **One failure path: three strikes, then stop — and `sampo why` explains it** — CLEAN — value 4 — effort S — risk low — category: failure
  Why: The pack has many refusal/error paths (guard denial, lease hold, scope refusal, taxonomy). The user's own words show repeated "refuses without saying how." One rule + one verb is the simple end state.
  Done when: any denial prints exactly one next step and three identical failures halt; no second error surface.

- **Cut subagent context to one line + diff hash; refuse launch above 8k tokens** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: The pack already launched 75 general-purpose agents a day and 13 untyped Opus stages using 101.6 Mtok. The simple fix is a hard cap at the spawn chokepoint, not a per-stage policy.
  Done when: no subagent launch exceeds the cap; the Board meters it.

- **One `sampo why <thing>` for every wait, denial or red state** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: Repeated user drops are "refused without saying how." A single verb that names the reason and the next step replaces a taxonomy.
  Done when: pasting any red/wait/denial into `why` returns one line; it is the only diagnostic surface.

- **Overlap review and land; speculative N+1 with two-phase apply** — PERFORMANCE — value 3 — effort M — risk med — category: speed
  Why: The user wants "incredibly fast." Serializing review→fix→accept→land is the slow part. But the simplest version is just overlapping the train, not full speculation — speculation adds rollback complexity.
  Done when: a lane's review and its land run concurrently; wall-clock per lane drops with no lost verification.

- **wild — The lead is a 5-token model, not Claude** — FEATURE — value 4 — effort L — risk high — category: core loop
  Why: If the lead only sees exceptions, its job is routing one decision, not reasoning. A tiny local model (the JARVIS box is free) is the simplest "lead" that can't burn budget or re-read 180k. Wild because it redefines the lead as a classifier.
  Done when: the exception inbox is served by a local model; a Claude lead is optional, not required.

- **wild — A "no-lead" conformance suite as a standing exam** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: "Everything automated" is unverifiable by vibes. The simplest proof is a bench that forbids the lead's tool calls and fails loudly where the loop can't run. This is the test that makes every other idea honest.
  Done when: a full task passes with the lead's tool calls disabled; it runs in CI.

- **wild — One keystroke does the whole day** — FEATURE — value 3 — effort M — risk med — category: surface
  Why: The user's phrasing "don't need to call tools or really do anything" is a UX target, not just an architecture one. The simplest surface is one input that does the whole queue, with an exception sheet when it can't.
  Done when: one key starts the day's work and returns only what only the user can do.

- **Delete the card layer that never fired; keep three verbs** — CLEAN — value 4 — effort M — risk med — category: scope
  Why: The ideas list is enormous (cards, decks, leagues, duels, markets). The pack's "What already exists" is small. The simple end state is: if a card never fired in 30 days it's deleted, and the surface is three verbs (find, call, show).
  Done when: the card count is bounded and `sampo doctor` retires the dead ones automatically.

- **wild — Provable zero-touch: the receipt is the spec** — FEATURE — value 3 — effort M — risk med — category: verification
  Why: The user wants proof it's cheap and touchless, not a claim. The simplest artifact is the end-of-run receipt that doubles as the conformance target — one file, designed, replayable.
  Done when: replaying the receipt reproduces the run with zero lead calls and within the cost bound.

- **One state folder, growth-bounded and secret-scanned, as the only source of truth** — SECURITY — value 3 — effort S — risk low — category: state
  Why: The pack has ledgers, state, archives, research folders. Simplicity says one bounded store, scanned on every session start, so "compact state that survives compaction" is real.
  Done when: there is one state directory with a hard size bound; a secret scan runs at start and a breach halts.

- **wild — Boring mode: a single flag that strips every experiment off** — FEATURE — value 3 — effort S — risk low — category: surface
  Why: The ideas pile is all new behavior. The simplest trust-builder is one flag that turns it all off and runs the plain, predictable path — the user's own "don't waste money doing the whole process."
  Done when: `--boring` disables every optional chore and the run is fully deterministic and cheap.

Next question: what is the concrete token budget and turn-count SLO for a "zero-tool-call lead" run, so the no-lead suite has a pass/fail number instead of "zero calls" alone?
Next question: which of the lead's current chores is *not* safely automatable today (a real user-only decision), so the exception inbox has a real, bounded list of what to surface?
