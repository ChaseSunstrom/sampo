# Brainstorm — lens: blind spots

- **Gate publication on a leak and secret check of the outgoing diff** — SECURITY — value 5 — effort M — risk low — category: security
  Why: T-7052 asked to ship landings publicly, pushes have a standing grant, and a benchmark run "leaked the Sampo plugin". Question missed: "what crosses a boundary unchecked?" Assumption: no outgoing-content check covers private state, transcripts or screenshots.
  Done when: a seeded token, home path and private task text in a test diff each make `sampo ship` refuse and name the line.

- **Sanitise all outside text before the mod restyles it** — SECURITY — value 5 — effort S — risk low — category: security
  Why: T-6956 shows security wasn't predicted. Assumption: restyled hook rows would carry command output, which may hold ANSI/OSC sequences or fake Sampo-looking verdicts.
  Done when: a hostile hook printing cursor moves, an OSC link and a forged "gate passed" row renders as inert, visibly quoted text.

- **Show when the running session is older than what landed** — FIX — value 5 — effort S — risk low — category: reliability
  Why: T-7052 asks "has finished work reached the user?" Assumption: an unstyled row may come from a stale installed mod or a session not reloaded, which looks the same as a bug.
  Done when: with the installed mod behind trunk, session start shows one line naming both versions and the reload step.

- **Audit every surface for text nobody designed** — CLEAN — value 4 — effort M — risk low — category: ui
  Why: the request says "a few other things aren't either". The missed question is wider than transcript rows: CLI verb output, permission and deny messages, wake-up lines, systemd notices, Remote Control on a phone.
  Done when: a checked list holds one captured sample per surface, each marked styled, fixed or host-owned.

- **Replace second-resolution ordering with a monotonic sequence everywhere** — FIX — value 4 — effort M — risk med — category: reliability
  Why: T-6952's flake ordered asks by capture second; at 16 lanes, ties are plausible in the product too, not only under test. Assumption: queue, mail and verdict records share this pattern.
  Done when: 100 records written in one frozen second read back in write order from every ordered store.

- **Contract-test every pair of readers of the same fact** — FIX — value 4 — effort M — risk low — category: reliability
  Why: T-6966 was gate and land disagreeing on `returned`. Ask it of board and CLI, runner and watchdog, lane brief and guard (T-6181: the guard refuses a bench the brief requires).
  Done when: a generated matrix of lane states gets identical answers from all readers, and a brief demanding a guard-refused command fails at creation.

- **Size runner width from live headroom** — PERFORMANCE — value 4 — effort M — risk med — category: performance
  Why: T-7049 fixed width at 16; the pack records load 35, an OOM-scope task and a "flaky under load" test. T-6426 showed idle slots too, so both over- and under-filling matter.
  Done when: induced memory pressure lowers width with no killed lane, recovery restores it, and each change records its reason.

- **Prove the local-only benchmark rule at the call site** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: the 2026-11-26 steer bans Claude benchmark runs, while older exam steers still name Haiku and Sonnet arms. T-7026 parity work could trip it.
  Done when: any exam or bench path requesting a Claude model refuses before a process starts, citing the newer steer.

- **Run a dead-man check on the watchers themselves** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: T-7060 and the hourly tick watch the pipeline. The same question one level up: a stopped sentinel, timer or bus looks healthy.
  Done when: killing the sentinel makes an independent unit wake the lead within a set bound, with zero model tokens.

- **File complaints from the user's own reactions** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: wild. Eight missed asks arrived as the user noticing something. A local model watches for "isn't rendered", "stalled", "why" and files the whole class, then sweeps for siblings. This also helps the context-drift question: each complaint gets a cause tag at capture.
  Done when: replaying this request files one task plus a sibling sweep listing other unstyled output, using local models only.

- **Predict tomorrow's asks and score the prediction** — FEATURE — value 3 — effort M — risk low — category: agents
  Why: wild. Nightly, a local model writes sealed guesses from open state (unshipped, stalled, hand-run, unmeasured, undesigned). Real captures score them, and the misses become new questions.
  Done when: a week's report shows hit rate against a baseline that just repeats recent asks.

- **Rehearse a day with the lead absent** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: wild. Stalled lanes, the starved runner, the idle lead and the sentinel were each found live. A sandboxed accelerated day with fake models and injected clocks would show where the queue stops.
  Done when: reintroducing the T-6966 disagreement makes the rehearsal report a lane with no next action.

- **Let a local vision model judge the screen like the user would** — FEATURE — value 3 — effort L — risk med — category: ui
  Why: wild. Structural tests only catch known row types; this complaint is visual mismatch. Screenshots stay on the user's hardware.
  Done when: on 20 labelled captures it flags the unstyled stop-hook row with a recorded false-positive rate.

Next question: For each thing the user found by looking, what signal already existed on disk beforehand, and why did nothing read it?
Next question: Which things were fixed to a hand-picked number or one environment (width, timeouts, terminal theme, installed version), and what happens when it changes?
