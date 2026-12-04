# Brainstorm — lens: proof beyond unit tests: UI, data, docs-vs-code, infra, performance

- **Replay the mod in a real pty and assert on the cell grid** — FEATURE — value 5 — effort M — risk low — category: UI proof
  Why: T-1217 (Claude Code paints the pane background #262626) is a bug unit tests and screenshots missed. Drive the real Claude Code with the mod under a pty, feed the output to a VT emulator, and assert cell-level facts: pane region, foreground/background colours, WCAG contrast, no overwritten prompt row. Store a golden grid per Claude Code version.
  Done when: reverting the T-1217 fix turns `sampo prove --ui` red on a colour assertion naming the cell range, and the fix turns it green.

- **Render every terminal surface across a width and colour matrix** — FEATURE — value 4 — effort S — risk low — category: device proof
  Why: assumption: the statusline, pane and `sampo` verbs are only ever seen at the author's width. Render at 40/80/200 columns, with `NO_COLOR`, 16-colour and inside tmux. Assert no line exceeds the width, no escape fragments are left, and truncation keeps the ids.
  Done when: a seeded wrap bug at 40 columns fails the matrix, naming the surface and width.

- **Prove the live page on a phone viewport** — FEATURE — value 4 — effort M — risk low — category: device proof
  Why: the live page is the user's remote surface (T-3659/T-3662 work), but the pack shows no proof it works on a phone. Use headless-browser mobile emulation to check touch targets ≥44px, no horizontal scroll, and that the key card is reachable in ≤2 taps, with the DOM text order captured as a reading-order transcript.
  Done when: shrinking a button below 44px fails `sampo prove --page --mobile` with the element's selector.

- **Let a cold child use the Board from text alone** — FEATURE — value 4 — effort M — risk med — category: UI proof, agents
  Why: all the pack's UI proofs check pixels or structure, none check "can a person do the job". A tool-less child gets only the accessibility tree/text dump and the user's sentence, and must say which control it would use for 5 fixed jobs (find the stuck lane, read last night's result, steer a tower, and so on). Failures are labelled "judged, not proven".
  Done when: removing the steer control from a fixture page makes the "steer a tower" job fail with the child's quoted reasoning.

- **Run the CI workflow's real steps locally in a clean container** — FEATURE — value 4 — effort M — risk low — category: infra proof
  Why: the README badge points at `.github/workflows/test.yml`, but the local gates (`fm doctor`, `roundtrip.py`, `bench_hooks.py`) are a separate list. Parse the workflow, run its `run:` steps in a clean container with the workflow's env, and diff the result against the local gate list.
  Done when: adding a step to the workflow that the local gates lack shows up as a named diff, and `sampo prove --ci` runs it.

- **Fit a complexity exponent per verb on synthetic state ladders** — PERFORMANCE — value 4 — effort M — risk low — category: perf and data proof
  Why: the repo carries 2,836 research files and 2,418 task files, and the Board-at-three-years idea checks one size. Generate 1×/10×/100× synthetic `.sampo` state, time each hot verb by instruction count, and fit the exponent. Flag any verb above roughly linear and label it "scales as n^k, measured on N points".
  Done when: a planted O(n²) scan in `fm next` is reported with exponent ≈2 and the file it reads.

- **Compare field hook latency with the bench** — PERFORMANCE — value 4 — effort S — risk low — category: perf proof
  Why: `bench_hooks.py` runs in the lab. Real sessions have timing data in transcripts and hook logs. Compare p95 observed in the field with the bench, per hook, and flag any hook where field ≥2× lab, since that means the bench no longer represents reality.
  Done when: a hook slowed only under a large transcript shows a field/lab ratio above 2 in the report while the bench stays green.

- **Report resident-context weight per diff** — PERFORMANCE — value 4 — effort S — risk low — category: perf proof
  Why: the user's lean-context ask notes cache reads are ~70% of tokens and the median first-reply context is 278k. Count tokens of everything a diff adds to what a fresh session loads (rules, skill index, hook text) and print "+N tokens resident" in the close receipt. A ratchet fails a change that adds more than a set number without removing the same amount.
  Done when: adding 2k tokens to `plugin/rules/sampo.md` fails the ratchet and names the file.

- **Add `sampo prove --watch` for sub-second affected proofs** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: assumption: proofs run at close, so the feedback loop is long. Watch the working tree, map changed files to proof recipes, and re-run only those, showing one status glyph per claim (proven/unproven/stale).
  Done when: saving a file re-runs only its mapped proofs within 1s on a small fixture, and the glyph flips on a seeded failure.

- **Run the gate on the second box and diff the receipts** — FEATURE — value 3 — effort M — risk med — category: devices, infra proof
  Why: the user asked for the JARVIS box's Sampo to be kept in sync (T-3895). Run the same proof set on both machines and diff the receipts. Differences name host-specific claims ("passes here, unproven there") instead of assuming portability.
  Done when: a planted dependency on a binary present only locally shows as "differs on jarvis" in one table.

- **Wild: Bisect a UI regression by visual diff** — FEATURE — value 4 — effort L — risk med — category: UI proof (wild)
  Why: the user reports "the pane looks off" in words. Replay the pty recipe at each commit, locate the first commit whose cell grid leaves the last-green golden, and file a task with both grids side by side. Extends `sampo bisect` (hunks) to a visual predicate.
  Done when: a seeded colour change 12 commits back is found by the bisect with the right commit.

- **Wild: Auto-bisect a perf regression from a change-point** — PERFORMANCE — value 4 — effort M — risk low — category: perf proof (wild)
  Why: when instruction-count history shows a step change, run `sampo bisect` with that metric over the commits in the window, unattended on idle hardware, and file a FIX naming the commit and the measured before/after with noise.
  Done when: a planted 30% instruction-count regression produces a task naming the right commit without a person starting it.

- **Wild: Shadow-run each refactored verb beside the old one on real calls** — SECURITY — value 3 — effort M — risk med — category: data and infra proof (wild)
  Why: T-0828 plans shadow mode only for compact output. Generalise it: for a refactored verb, run the old implementation read-only beside the new one on real invocations for N days, log structural output diffs, and promote only at zero unexplained diffs. A refactor that touches Ward or hook paths also compares allow/deny decisions.
  Done when: an injected one-field output difference appears in the shadow log within one call, and promotion refuses until it is explained.

- **Wild: Show a proof-age glyph in the statusline** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: the unproven rollup is only visible when asked for. One glyph (● proven, ◐ partly unproven, ○ stale) with a count, coloured from the tower's palette, puts honesty where the user already looks. It reads receipts only, with no model call.
  Done when: marking one claim stale on the current branch changes the glyph on the next statusline refresh.

Next question: Which proof recipes does the user actually read or act on, versus the ones only the gates consume, so that the surfaces for proof live where they look?
Next question: Which of the proofs above can themselves run against a fake host (Claude Code stub of a future version) so that host updates, the largest source of silent UI breakage, are caught before the user sees them?
