# Brainstorm — lens: user value

- **Render the "Ran N stop hooks" row in the mod's style** — FIX — value 5 — effort S — risk low — category: terminal rows
  Why: this is the user's direct complaint. Assumption: the mod API can restyle this row; if it can't, record that limit and find the nearest supported surface.
  Done when: a render test of a three-hook turn shows the mod's glyph, indent and colour, collapsed and expanded.

- **Inventory every transcript row type and style the stragglers** — FIX — value 5 — effort M — risk low — category: terminal rows
  Why: "a few other things aren't either". Assumption: candidates are hook errors and blocks, compaction notices, interrupts, permission denials, background task notices, slash-command output, API retries and subagent summaries.
  Done when: a checked-in table marks each observed row type styled or unsupported with a reason, and every styled one has a fixture.

- **Fail tests on any unclassified row type** — FEATURE — value 5 — effort M — risk low — category: coverage
  Why: the user had to spot the gap by eye. The standing rule turns every steer into an automatic check; `mods/sampo-ui/tests/` can hold it.
  Done when: adding a fixture with an unknown row type turns the suite red and names it.

- **Give unknown rows a consistent fallback frame** — FEATURE — value 4 — effort S — risk med — category: resilience
  Why: assumption: Claude Code releases add row kinds, and a generic renderer would keep them visually consistent without hiding text.
  Done when: a synthetic unknown row renders in the common frame with its full original content.

- **Expand the hook row into who ran, how long and what happened** — FEATURE — value 4 — effort M — risk low — category: legibility
  Why: assumption: "3 hooks" alone doesn't say whether anything mattered. T-0795 asks for plain receipts, and hook latency is already benchmarked.
  Done when: expanding shows each hook's name, duration and pass, block or error, where the host supplies them.

- **Stay quiet on healthy hooks and stand out on blocked ones** — FEATURE — value 4 — effort S — risk low — category: noise
  Why: assumption: long autonomous runs repeat this line constantly, burying the one that stopped the turn.
  Done when: passing hooks take one dim line, while a blocked or failed hook shows its reason without expanding.

- **Warn when a Claude Code update breaks the mod's rendering** — FEATURE — value 4 — effort M — risk low — category: drift
  Why: assumption: row shapes change between host versions, so styling can silently regress.
  Done when: `sampo doctor` names the installed version and any row matcher untested or unmatched on it.

- **Replay real sessions into a before-and-after contact sheet** — FEATURE — value 4 — effort M — risk med — category: visual proof
  Why: unit assertions can miss mismatched spacing or colour; `pictures.test.tsx` suggests picture testing exists (assumed reusable). Redact content before saving.
  Done when: one command renders every row type in dark and light themes into a single reviewable image.

- **Match the docked pane background to the terminal** — FIX — value 3 — effort S — risk med — category: consistency
  Why: T-1217 records the host painting the pane #262626, the same class of visual mismatch. It may not be overridable.
  Done when: a capture shows matching backgrounds, or the host limit is documented and the pane palette is designed around #262626.

- **Keep every styled row readable at narrow widths and without colour** — FEATURE — value 3 — effort S — risk low — category: accessibility
  Why: assumption: the user may view sessions over tmux and Remote Control (the keepalive ask), including on small screens.
  Done when: fixtures at 40 columns and `NO_COLOR` keep status distinguishable with no broken wrapping.

- **Close each turn with one forged receipt** — FEATURE — value 4 — effort L — risk med — category: receipts
  Why: wild; folds hooks, tests, files changed, task state and tokens into one card, answering "what just happened?". Builds on T-0795.
  Done when: a finished turn shows one expandable card whose figures match recorded data, with unknowns omitted.

- **Point at an ugly row and have Sampo fix it** — FEATURE — value 4 — effort L — risk med — category: self-repair
  Why: wild; the user's complaint becomes a command that captures the row's structure, makes a redacted fixture and queues a red-first task.
  Done when: running it on an unstyled row files one local task containing a failing render test.

- **Strike the anvil once per hook** — FEATURE — value 2 — effort M — risk med — category: motion
  Why: wild; extends the forge theme, where heat means "running now" (2026-11-03 steer), into the terminal. Assumption: the mod can animate this row.
  Done when: running hooks glow, settle to static marks on completion, and reduced motion disables it.

Next question: Which exact rows did the user see unstyled, on which Claude Code version, and can the mod API intercept each one?
Next question: Should consistency mean every row looks branded, or that routine host noise disappears until it needs attention?
