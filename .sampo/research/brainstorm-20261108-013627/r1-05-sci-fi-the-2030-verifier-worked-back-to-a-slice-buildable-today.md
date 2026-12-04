# Brainstorm — lens: sci-fi: the 2030 verifier, worked back to a slice buildable today

- **Add a surface-agreement probe** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: the same fact is shown in several places (Board, statusline, `sampo lane ls`, site genesis data), and the pack shows them drifting: 22 "unmerged" lanes refusing builders, and a live server serving stale code for hours. Assumption: a handful of named facts (open tasks, lanes, tower state, build id) can be read from each surface without a model.
  Done when: `sampo prove --agree` fetches ≥5 named facts from every surface that shows them, and a planted off-by-one in one surface turns it red, naming that surface.

- **Mine invariants from the state folders** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: `.sampo/tasks` (2418 files) and `.sampo/research` (2836) hold real histories, and the pack's bugs were broken invariants nobody had written down (merged lane still counted as open). Daikon-style mining proposes candidates; the user and gates accept them.
  Done when: a model-free miner emits ≥10 candidate invariants from existing state, and accepting one makes a hand-corrupted file fail `sampo doctor`.

- **Round-trip the diff back into a request** — FEATURE — value 5 — effort M — risk med — category: user value
  Why: "does it do what the user meant" is the request's hardest clause, and unit tests can't answer it. A tool-less child sees only the diff, tests and close note and writes the ask it thinks was made. A judge then lists the words of the user's verbatim ask that nothing in the reverse brief covers.
  Done when: closing a task with a planted half-implemented ask prints "not reflected: <phrase>", and a faithful close prints none.

- **Add `sampo scan <file|verb|url>`, claims by object** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: receipts today are per task. When a user asks "is this README section true?" they need every claim made about an artifact (docs, commit messages, close notes, skills) with its proof state and age. Assumption: claims can be matched to artifacts by path and verb name.
  Done when: scanning a file lists ≥1 claim from docs and ≥1 from task history, each labelled proven / unproven / stale.

- **Teach a check by doing it once** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: the user's real checks are hand ones (open the Board, eyeball the pane colour, read the statusline), and the pack lists hand closes as toil. `sampo prove --teach` records the commands and a page or screen snapshot, then stores them as a replayable recipe with an explicit "human eyeballed" residual.
  Done when: a taught recipe replays headless and goes red when the observed output is changed.

- **Route a plain sentence to a probe** — FEATURE — value 5 — effort M — risk med — category: user value
  Why: the user speaks in claims ("merged lanes don't block builders"). `sampo verify "<sentence>"` picks a recipe, runs it, and returns the evidence. If no recipe fits, it says "unproven: cheapest probe is X" rather than guessing, which matches the request's rule about labelling.
  Done when: five sentences from recent asks each resolve to a run or an explicit "no recipe", and none returns a bare "ok".

- **Time the experience at the surface** — PERFORMANCE — value 3 — effort S — risk low — category: performance
  Why: `bench_hooks` measures hooks and the tests measure CPU, but the user feels Board load, statusline refresh and first-reply context (278k tokens). Add a stopwatch from the user's side with a per-surface budget.
  Done when: `sampo prove --feel` prints p50/p95 for Board load, statusline tick and a cold `sampo` verb, and exits non-zero past budget.

- **Orbit the UI across a state matrix** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: the pane-colour bug (T-1217) and the pane/band layout problems show one render isn't enough. Render empty / loading / error / long-data × narrow / wide × reduced-motion × theme, and assert on the accessibility tree, reporting pixels only as the residual.
  Done when: the matrix runs headless in <60s and a planted truncation in the narrow viewport fails exactly that cell.

- **Split every proof bundle into a public digest and local evidence** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: "work in progress is published" and `genesis live` publish data, while proofs hold screenshots, paths and prompts. Keep full evidence local and publish only hashes, verdict words and counts.
  Done when: a planted private path in evidence appears in the local bundle and nowhere in anything `genesis live` publishes.

- **Score each probe kind by what it actually caught** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: the proof catalogue only grows (hundreds of ideas, no retirement). Count, per probe kind, how often it was the first to go red before a user correction, against its cost in seconds. Surface the never-red expensive ones as candidates to cut.
  Done when: a table lists every probe kind with catches, runs and cost, and the top-3 "never caught anything" are named.

- **Compare first real use with the test fixtures** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: the user hit things tests never saw (renamed plugin skills, stale sessions). On a new feature's first N real calls, log the input shape and flag any that no fixture resembles, then file a fixture task.
  Done when: a feature invoked with an unseen argument shape produces a "fixture gap" entry with the shape, redacted.

- **Wild: predict the user's verdict with a shadow-user judge** — FEATURE — value 3 — effort L — risk med — category: agents
  Why: assumption: steers and reopen history are enough to model what the user would accept. The prediction is always labelled "predicted, unproven", is calibrated against actual reopens, and is never allowed to close anything.
  Done when: on 20 past closes, predictions are scored against reopened vs not-reopened, with the hit rate printed next to a coin-flip baseline.

- **Wild: write each verdict in a fixed glyph grammar** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: a verdict reduced to {subject, method, scope, tree, age, residual} can be diffed, sorted and drawn as one small glyph in the statusline, so two verdicts become comparable at a glance, like a heptapod sentence in Arrival.
  Done when: any verdict round-trips between text and glyph losslessly, and the statusline shows the glyph for the open task.

- **Wild: badge every README sentence with its proof age** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: the README is being rebuilt with real visuals, and the site is public. Render each verifiable sentence with a small badge (proven 2d ago, unproven, stale) on the site only, so readers see what is checked.
  Done when: changing code that a sentence cites flips its badge to stale on the next site build.

Next question: Which of these checks does the user ever run by hand today, and what is the earliest signal that a check they didn't ask for would have saved them a correction?
Next question: What does a verdict need to look like to be believed at a glance on a phone, with no scrolling and no jargon?
