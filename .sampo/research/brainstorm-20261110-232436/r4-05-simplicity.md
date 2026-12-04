# Brainstorm — lens: simplicity

Lens: simplicity. The pack’s own diagnosis — “the gap is between exists, used and effective” — is the simplest, most damning line in it. Most existing machinery (13-capability grid, coverage cells, lens rates, ceremony profiles, 2836 research files, 9-panel Board) is *added* complexity the user never asked for. So this lens goes against the grain of Round 4’s “add what’s missing” and says: the biggest win is *removing* the user’s work and the system’s self-attention.

- **Delete the user-facing “continue”/“next” verbs** — CLEAN — value 5 — effort M — risk med — category: UX
  Why: evidence — 54 steers from “fixed”-without-check, plus idle-until-told-continue (T-4157: 10.5 h idle). The user should type a *want*, not a verb. `sampo next`, `continue`, `pause` become internal states; the surface is one input box and one output. Assumption: one box replaces the verb set without losing control.
  Done when: a task can be started, paused and resumed with zero CLI verbs; the 573-message replay shows zero “continue”-type messages needed.

- **Collapse the 9-panel Board to “what’s running / what’s wrong / what I should see”** — CLEAN — value 5 — effort M — risk low — category: UI
  Why: the user’s own words: they don’t want to “check.” Nine panels force scanning. The 3 that matter (running, wrong, next) cover every stated need; the rest (dependency graph, CPU-by-kind, model-per-job) are self-monitoring nobody reads.
  Done when: `sampo watch --web` opens to 3 panels; a cold reader answers “what’s wrong?” in <10 s without a legend.

- **One memory, one file, no hook chain** — CLEAN — value 4 — effort M — risk med — category: architecture
  Why: evidence — steers live in session transcripts, a hook chain, and memory lines; 64% of JARVIS messages were never counted. The *simplicity* fix is a single append-only `steers.md` with class tags, read at decision time. No chain, no classifier daemon.
  Done when: `cat steers.md` contains every standing steer; deleting the hook directory loses nothing measurable.

- **Cut the 13-capability grid to the 3 the user actually scores** — CLEAN — value 4 — effort S — risk low — category: meta
  Why: the user’s standing rule demands coverage by grid, but the *request* names exactly three axes: think/reason/finding, speed, cost. Everything else is self-referential. A 3-axis scoreboard is legible; a 13-row grid is a report nobody reads.
  Done when: the morning card and every task close score on exactly 3 axes; the grid exists only as an internal audit, not a user surface.

- **Delete every detector that only prints** — CLEAN — value 5 — effort S — risk low — category: trust
  Why: verbatim from the session: “Detectors that only print a line… changed nothing.” The simplest possible product has zero print-only features. Every remaining check either blocks, files a task, or moves a number.
  Done when: `sampo doctor` lists zero checks whose only output is a log line.

- **One self-question, not a preflight chain** — CLEAN — value 4 — effort S — risk low — category: reasoning
  Why: multiple brainstorms proposed preflight ladders, forensics-replay, guard-as-reasoning — each a chain. The simplest reasoning aid is one forced sentence before acting and before “done”: “What would make this wrong?” No chain, no model, one token-budget.
  Done when: the pre-reply gate is a single prompt; the 573-message replay shows it catches the top 3 steer classes.

- **Local model is the default, frontier is the exception** — PERFORMANCE — value 5 — effort L — risk med — category: cost
  Why: the user explicitly wants local models “measured against Claude” and cheap. Simplicity = one routing rule (local by default; frontier only when the local verifier fails or the task is L). Not a router table with N profiles.
  Done when: >70% of S/M tasks run on local with no frontier spend; a single `SAMPOROUTE=local` env var flips the whole system.

- **The other machine is one line, not a registry** — FIX — value 4 — effort S — risk low — category: remote
  Why: T-4157 and the JARVIS findings show sibling boxes blind to the same bug. Simplest form: before “shipped,” `sampo proof` runs the same check on the named sibling. No probe registry, no versioning — one noun, one command.
  Done when: a “shipped” claim on one box fails if the named sibling has the same red gate.

- **`sampo forget` — clear context per task** — FEATURE — value 3 — effort S — risk low — category: state
  Why: session length degrades work (a stated FIX). The simplest counter is not compaction algorithms; it’s a clean break: new task = fresh context, plus the one `steers.md` and the 3-axis score. Nothing else carried.
  Done when: starting a task clears all prior-turn context except `steers.md`; a 29-h session shows no carry-over drift.

- **wild — “Sampo is a git hook and a file”** — CLEAN — value 5 — effort L — risk high — category: meta (wild)
  Why: the pack has 9306 files, 2836 research, 2457 plugin. The simplest true form: one `hook` that runs on commit, one `state.md` the model reads. Everything else (Board, lanes, train) is a *view* over that file, not machinery. Boldly delete the engine.
  Done when: `ls` shows one hook + one state file as the *source of truth*; all surfaces are derived views.

- **wild — “The user never types a verb again”** — UX — value 5 — effort M — risk med — category: UX (wild)
  Why: combine #1 + #8: the interface is one free-form box. Sampo classifies intent locally, routes, and acts. Verbs are a legacy of a CLI that the user outgrew.
  Done when: 20 consecutive tasks complete from free-form sentences only; zero verb tokens in the input log.

- **wild — “Sampo explains itself in one sentence when it errors”** — UX — value 4 — effort S — risk low — category: UX (wild)
  Why: the pack’s guard stack produces “106 of 6” and parse-gap noise. Simplicity for the user: any failure becomes one plain sentence (“I stopped because X, next I’ll try Y”). No stack, no counter.
  Done when: every error path renders to exactly one sentence; no raw guard output reaches the user.

- **Do less: the README is one screen, not a museum** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: the README is a 9-panel tour of machinery. The user’s need is “does it work on my repo?” Simplicity: one install, one example, one link. The rest is in the 3-panel Board.
  Done when: README is <80 lines; a new user reaches a green gate in 2 commands.

Next question: Of the existing 20+ self-monitoring mechanisms, which three produce a measurable change in a steer-class this month, so we know which to *keep* and which to delete?
Next question: If we delete the CLI verb set, what is the single minimal control the user *still* needs (the emergency stop), and can it be one word?
