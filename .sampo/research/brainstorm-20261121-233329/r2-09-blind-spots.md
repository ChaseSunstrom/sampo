# Brainstorm — lens: blind spots

- **Replay real history through the unattended guard** — FIX — value 4 — effort M — risk low — category: guard
  Why: T-5379's guard hard-denied ordinary commands because HOME, TMPDIR and similar variables matched its state-variable list. Question missed: "What does a safety control deny that was fine?" Nothing measures the false-positive rate.
  Done when: `sampo guard replay --days 30` runs logged commands through the current guard and lists every denial that originally ran green. CI fails if the count rises.

- **Give every always-on surface an idle-cost budget** — PERFORMANCE — value 5 — effort M — risk low — category: overhead
  Why: The Board page costs about a core, and the sampo-ui mod costs about half a core per busy session. Question missed: "What does Sampo cost the machine while the user does nothing?" Each surface (page, mod, hook, daemon, MCP server) declares a CPU and memory budget, and `sampo doctor` measures it.
  Done when: Doctor prints a measured-vs-budget row for each surface and exits nonzero when one is over.

- **Bound every published metric by physical limits** — FIX — value 3 — effort S — risk low — category: observability
  Why: The CPU panel showed 'peak 438 cores' on 16 cores. Question missed: "Which displayed numbers could be impossible?" Each metric declares min/max bounds (cores ≤ nproc, percentages ≤ 100, durations ≥ 0). An out-of-bounds value renders as 'bad sample' and files a task.
  Done when: Feeding the panel a lifetime-CPU sample renders 'bad sample', not a peak.

- **Run surfaces under a synthetic high-load profile in tests** — PERFORMANCE — value 4 — effort M — risk med — category: reliability
  Why: The Board took 10.8 s cold at load 22. Tests presumably run on idle machines. Question missed: "How does each surface behave on the user's busiest day?" Cold-start p95 is tested at load 20.
  Done when: A load-profile test fails if any surface's first paint exceeds 3 s at load 20.

- **File every close-review MEDIUM as a task before the lane closes** — FIX — value 4 — effort S — risk low — category: close-out
  Why: T-4268 and T-3362 were close-review MEDIUMs that the user later had to ask for, as T-5557 and T-5560. Question missed: "Where do known findings go to be forgotten?"
  Done when: Closing a lane with an unfiled MEDIUM or higher finding is refused. A test covers it.

- **Auto-file a task when anything waits on a hand-run command** — FEATURE — value 4 — effort M — risk low — category: autonomy
  Why: In T-5561, eleven accepted lanes sat out a round waiting for a hand-run command. Question missed: "Which step still needs a human or agent to type something?" Any wait whose resolving command is already known gets a hand-step record. Three repeats in a week file a "make the land do this" task.
  Done when: A simulated stale-lane wait produces a hand-step row, and the third repeat files a task.

- **Turn each past red-trunk and review-finding class into a card checker** — FEATURE — value 5 — effort M — risk low — category: cards
  Why: This ties the card ask to the blind spots. Red trunks (docs cap, import-time regex compile, 160-character index lines) and reviewer findings (unescaped URL sink) are recurring classes. Today these are one-off fixes, and cards have no calls. Each class ships as a checker-only card that edit-time hooks, builder briefs and local models can call.
  Done when: Four named classes each have a card, and a seeded violation of each makes `sampo card call` return checker_failed.

- **Govern the sampo-ui mod's motion by focus, load and battery** — PERFORMANCE — value 3 — effort S — risk low — category: delight
  Why: Full motion costs 54–78% of a core, and reduced motion still costs 11–61%. Animation is pausable at no loss to the user. The motion steps down to a still frame when the terminal is unfocused, load is above the core count, or the machine is on battery.
  Done when: With the pane unfocused, measured CPU for the mod is under 3% of a core over 40 s.

- **Wild: Keep an ask-miss ledger that tunes the brainstorm lenses** — FEATURE — value 4 — effort M — risk low — category: meta
  Why: Eight asks reached the user unpredicted. Every user ask is tagged with the lens or question that should have caught it, a miss rate is kept per lens, and lens weights follow it. This extends T-0829's lens scaling from "went dry" to "missed things". Assumption: asks can be reliably classified by a cold child.
  Done when: `sampo brainstorm misses` prints the miss rate per lens from the last 30 asks.

- **Wild: Run a chaos day in a sandbox clone** — SECURITY — value 4 — effort L — risk med — category: resilience
  Why: The unpredicted asks form a pattern: stale lane, red trunk, loaded machine, hostile URL, over-denying guard. A nightly job injects each fault class into a scratch clone and checks that Sampo self-heals or files the right task. Assumption: clones are cheap on this machine.
  Done when: The morning digest lists each injected fault with caught, healed or missed, and a missed one files a task.

- **Wild: Add a pre-mortem card at task close** — FEATURE — value 3 — effort M — risk low — category: cards
  Why: A local model card reads the diff and the test results and answers "what will the user ask about this next week?". It files up to three deferred tasks with evidence. That is the blind-spot question asked mechanically on every close. Assumption: a local model can ground the answers in the diff.
  Done when: Closing a task writes a pre-mortem file with at most 3 items, each citing a file:line.

- **Scan outbound text sinks for attacker-chosen content** — SECURITY — value 4 — effort M — risk low — category: injection
  Why: outside.py:46 filed an attacker-chosen URL as a claim's source. Existing ideas list "mark untrusted sinks". The gap is a provenance label (own, model, web, repo) carried on each string, and a check that no model- or web-labelled string reaches a source, path, command or URL field unescaped.
  Done when: A test feeds a poisoned claim line to each of the 10 highest-traffic writers, and none stores the planted URL as a source.

Next question: Which of Sampo's own derived verdicts (joined run ok, accepted lane, stale affected check) can disagree with the raw record underneath, and who reconciles them?
Next question: Which resources do the user's other sessions (kith, second laptop) share with Sampo's overhead, and what does the user lose when Sampo takes them?
