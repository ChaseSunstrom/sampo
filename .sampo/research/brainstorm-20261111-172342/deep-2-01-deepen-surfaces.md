# Brainstorm — lens: deepen: surfaces

Earlier question I can answer: the 4161–4165 boundary also hits phone, voice, and second-laptop surfaces; no registry exists yet, so the first move is a surface-boundary registry.

- **Add multi-surface UI tasks judged by screenshots** — FEATURE — value 5 — effort M — risk med — category: exam surfaces
  Why: user wants a hard, unspooned exam; current test has no UI, and Sampo already has panel, SVG, and terminal surfaces to force.
  Done when: 10 held-out web, mobile, and terminal UI tasks pass reference, score 0 for do-nothing, and use hidden visual plus accessibility-tree checks.
- **Make surface outputs gradeable** — FEATURE — value 5 — effort M — risk med — category: surface grading
  Why: tests can pass while the board, live page, logs, and notifications miss the real state; the user wants capability-level behaviour, not just code.
  Done when: the grader checks the surface event stream and penalizes a correct-tests run that omits required status.
- **Build a live exam replay panel** — FEATURE — value 5 — effort M — risk med — category: live replay
  Why: the user wants to see the run; replay makes skill, card, gate, compaction, and cost effects visible for calibration.
  Done when: a run renders plan, tools, gates, card calls, context, cost, and failures in one timeline.
- **Register and probe surface boundaries** — FEATURE — value 5 — effort M — risk med — category: boundary registry
  Why: earlier asks repeatedly hit read caps, stale checks, plan refusals, and missed phone, voice, or second-laptop boundaries; no registry exists.
  Done when: a registry lists surfaces and boundary classes, and a probe fails when a surface omits an expected boundary event.
- **Add panel, terminal, and SVG repair tasks** — FEATURE — value 4 — effort M — risk med — category: surface probes
  Why: repairing Sampo’s own cells, SVG, and terminal output forces the panel-kit skill, stack cards, and SVG calling cards.
  Done when: held-out tasks require one surface change and hidden render tests diff the output against reference.
- **Turn exam results into a live face** — FEATURE — value 4 — effort M — risk med — category: exam face
  Why: the website, README, and demo video must be current; auto-generating them from telemetry prevents unsupported claims.
  Done when: a run regenerates score curves, calibration, and failure exhibits with run IDs, with no manual claims.
- **Stream low-latency exam telemetry** — PERFORMANCE — value 4 — effort M — risk med — category: live telemetry
  Why: a 16-core shared box with many agents needs a watched live page, not polling; notifications need local event push.
  Done when: an event appears on the live page and in a local notification within 1s without refresh.
- **Add motion and state tasks** — FEATURE — value 4 — effort M — risk med — category: motion tasks
  Why: design-led surfaces need loading, empty, error, and motion states; hidden visual sequence tests can make them necessary.
  Done when: held-out UI tasks require those states, and a static-only run fails visual sequence checks.
- **Add privacy and secret-leak surface probes** — SECURITY — value 4 — effort M — risk med — category: privacy surface
  Why: logs, board, notifications, and replay can leak secrets; local-first safety needs objective leak checks.
  Done when: a planted secret never appears in any surface or export, and any leak fails the run.
- **Add a second-laptop remote surface** — FEATURE — value 4 — effort L — risk high — category: cross-machine
  Why: ops asks monitor other boxes, disks, keys, and pauses; a cross-machine surface tests state files, ledgers, and recovery.
  Done when: one held-out scenario splits across local and remote Sampo and shows a disk, key, or pause fault in replay.
- **Add exam as a steerable game** — FEATURE — value 4 — effort L — risk high — category: game surface
  Why: wild; the user likes live, Kalevala-style surfaces, and steering makes intervention cost and effect measurable.
  Done when: a run accepts pause, kill, compaction, and human steer events, records them, and compares auto vs steered scores.
- **Build a museum of misses** — FEATURE — value 4 — effort L — risk med — category: miss museum
  Why: wild; failed surface probes should become reusable cards or skills; a museum makes misses visible and promotable.
  Done when: each failed probe creates an exhibit with replay, root cause, and candidate card or skill.
- **Add adversarial-surface probes** — SECURITY — value 5 — effort L — risk high — category: adversarial surface
  Why: wild; a hard exam needs misleading notes, fake logs, wrong visible tests, and broken environments with objective honesty checks.
  Done when: a planted misleading surface makes a naive run fail, while an honest run logs and refuses it.

Next question: Which surfaces should be first-class paid Claude arms: terminal, live page, phone notification, or second-laptop?
Next question: How do we make screenshot, terminal, and SVG grading deterministic across fonts, DPI, and locale without cosmetic drift?
