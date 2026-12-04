# Brainstorm — lens: bold bets

- **Land a finished lane in one transaction** — FEATURE — value 5 — effort L — risk high — category: landing pipeline
  Why: The median builder-done to trunk time is 40 h (p90 136 h), and the lead's causes A–F each sit at a separate hand-off (pilot, take-back, close, train). Assumption: collapsing those hand-offs into one `sampo land` that either lands or reports a single reason is safe. Keep the existing gates as checks inside the transaction, not as stages a lane waits between.
  Done when: On a fixture repo with 20 green lanes, every lane reaches trunk or returns one named reason in under 10 min, with no "[lane pilot: not started]" or "parked" state.

- **Sampo as a GitHub Action: labelled issue in, certified PR out** — FEATURE — value 4 — effort L — risk high — category: distribution
  Why: The pack says Sampo is general (any repo, any language) and works headless, but it only runs on the user's machine. Assumption: some users would want it on a CI runner. Outward publishing and secret handling need a confirmation step.
  Done when: A test repo with a labelled issue gets a PR whose checks pass on a clean runner, and a grep of the job log finds no token or private path.

- **Portable packs: export a repo's gates, cards and lane kinds as one importable bundle** — FEATURE — value 4 — effort M — risk med — category: portability
  Why: `fm lib show` already holds cards, and the constraint says nothing may be specific to one repo. Assumption: a new repo should inherit a working discipline set, not rebuild it.
  Done when: A pack exported from repo A installs into an empty repo B, and `sampo doctor` passes there with no edits.

- **Stage the Board as a forge floor, one station per lane** — FEATURE — value 3 — effort M — risk low — category: UI and motion — wild
  Why: The Board is a set of panels, and the pack asks for motion that explains state. Each lane becomes a station whose heat shows running, whose anvil strikes on each gate, and whose cooling shows parked. Assumption: a spatial view reads faster than tables when lanes pile up.
  Done when: With 30 fixture lanes in mixed states, a screenshot test shows each station's state matches the JSON snapshot, and reduced-motion mode shows the same states without animation.

- **Shift handover report every eight hours** — FEATURE — value 3 — effort S — risk low — category: operations
  Why: The user reads logs hours or days late, and the lead has to re-derive state each time. A fixed-format report (landed, parked, what only the user can do) gives the next reader the state at once. Assumption: an 8-hour cadence fits how the user works.
  Done when: The report for a fixture day has the same three sections every time and lists each parked lane with its reason in one line.

- **Give verify the GIL-aware split: CPU work in processes, I/O in asyncio** — PERFORMANCE — value 4 — effort M — risk low — category: concurrency
  Why: The standing rule treats the GIL as a design constraint and requires 1-vs-N benchmark evidence. The runner is 16 to 32 wide, and CPU-bound hooks and scans run in one interpreter. Assumption: the hot path is CPU-bound in verify and scan, not in lane I/O.
  Done when: A 1-vs-N benchmark on the scan step is committed with its ratio in NUMBERS, and the process pool shows a throughput gain above 1.5x at 8 workers.

- **Make every pipeline stage a sandboxed plugin with a manifest** — FEATURE — value 3 — effort L — risk high — category: architecture — wild
  Why: Stages are hard-wired, so each fix has to touch the runner. A manifest per stage (inputs, outputs, timeout, permitted paths) would let a stage be swapped or disabled without touching the core. Assumption: the stage count is small enough to version by hand.
  Done when: Swapping the pilot stage for a stub that returns a fixed verdict runs the whole land with no edit to the core, and the manifest check rejects a stage that writes outside its declared paths.

- **Bid on public bug reports, with a human gate before any post** — FEATURE — value 2 — effort L — risk high — category: outreach — wild
  Why: The engine could find and verify fixes for public projects. Assumption: the user would rather see proposals than have Sampo post. Nothing leaves the machine until the user approves each message, because publishing is outward and hard to reverse.
  Done when: A reproducible bug in a fixture project produces a draft PR and a message, and nothing is sent until an explicit approval is recorded.

- **Give every lane a timed bet on whether it lands by its deadline** — FEATURE — value 2 — effort S — risk low — category: forecasting — wild
  Why: The lead guesses when lanes will land, and the guesses are not scored. Recording each prediction and its outcome gives a calibration signal for the runner's priorities. Assumption: a few hundred lanes are enough for the score to mean something.
  Done when: After 50 fixture lanes, the calibration page shows predicted against actual landing times, with the error printed.

- **Run the whole pipeline from one command line with a named profile per user mode** — CLEAN — value 3 — effort S — risk low — category: simplicity
  Why: Flag combinations are the friction the user keeps hitting. Named profiles (quiet, fast, cheap, careful) replace long flag sets. Assumption: three or four profiles cover real use.
  Done when: `sampo run --profile cheap` and the same flags written out produce identical run plans, shown in a diff test.

Next question: Which of these would the user actually run unattended for a week, and what would make them stop trusting the land?
Next question: What does a land look like to the user at 3 a.m. when it fails, and is that the signal the Board shows?
