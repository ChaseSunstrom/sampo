# Brainstorm — lens: unspoken needs

- **Restyle the "Ran N stop hooks" line in the mod's visual language, with each hook's name, result and duration** — FIX — value 5 — effort S — risk low — category: transcript rendering
  Why: this is the user's direct complaint. Assumption: the mod API lets this system row be overridden.
  Done when: a render test with three stop hooks shows the mod's gutter, glyph and palette, collapsed to one line, with failures expanded.

- **Inventory every transcript row type and render each one through a single shared row component** — FIX — value 5 — effort M — risk med — category: transcript rendering
  Why: "a few other things aren't either" means the user shouldn't have to name them one by one. Assumption: candidates include hook errors, compaction, interrupts, background-task notices, slash-command output, permission denials, API retries and agent summaries.
  Done when: a table lists each row type as styled or "host won't allow", and a fixture test fails if any styleable type falls through to default rendering.

- **Detect unstyled rows automatically from real session transcripts** — FEATURE — value 5 — effort M — risk low — category: self-checking
  Why: the user's steer requires every steer to become an automatic check. New Claude Code releases may add row types (assumption).
  Done when: `fm doctor` replays recent local transcripts and names each row shape with no renderer, with a count and no content sent anywhere.

- **Add a golden terminal screenshot suite for the whole transcript** — FEATURE — value 4 — effort M — risk low — category: visual testing
  Why: `pictures.test.tsx` exists, and T-1217 shows a visual mismatch (#262626 background) that only real painting reveals. Assumption: current tests check components, not a full composed transcript.
  Done when: a pty capture of a scripted session is compared at 80 and 160 columns, in dark and light, and a default-styled row fails it.

- **Make the docked pane, transcript rows and band share one background and token set** — FIX — value 4 — effort S — risk med — category: consistency
  Why: T-1217 is still only captured, and it is the same class of "doesn't match" complaint. Assumption: if the host forces the colour, the tokens should adapt to it.
  Done when: a capture shows no unintended background seam between the pane and the transcript.

- **Turn hook noise into one quiet receipt per turn that speaks up only when something matters** — FEATURE — value 4 — effort M — risk med — category: signal
  Why: close-out legibility (T-0795) is deferred. Assumption: the user cares whether the gates passed, more than that three hooks ran.
  Done when: a clean turn ends in one line such as "gates held · 3 hooks · 1.2s", and a blocking hook shows its reason and next action.

- **Rewrite Sampo's own hook messages so they are designed output rather than raw strings** — CLEAN — value 4 — effort S — risk low — category: voice
  Why: assumption: some off-style text is Sampo's hook feedback, which the plugin controls even where the host frame is fixed. The rename also requires visible surfaces to read as Sampo.
  Done when: all hook stdout and block reasons come from one formatter, and a test finds no "Foreman" or ad-hoc prefixes in visible text.

- **Degrade cleanly where the mod cannot render** — FEATURE — value 3 — effort M — risk low — category: portability
  Why: the standing rule says Sampo isn't Claude Code-specific. Narrow terminals, no truecolor and a disabled mod are assumed cases.
  Done when: plain, 16-colour and 60-column snapshots stay readable, with no broken box characters and with state shown by glyph as well as colour.

- **Let the user point at any ugly line and file it** — FEATURE — value 3 — effort M — risk low — category: feedback
  Why: the user had to describe the row in words. A `/sampo ugly` command could capture the last rendered rows and their types.
  Done when: running it creates a task carrying the redacted row shapes and a local capture.

- **Show stop hooks as the rynd bar turning over the millstone, striking when each gate holds** — FEATURE — value 3 — effort M — risk med — category: motion
  Why: wild. The steers favour fluid motion and heat as the "running now" signal. Assumption: the row can animate while hooks run.
  Done when: running hooks glow, finished ones settle to static glyphs, reduced-motion disables it, and the hook benchmark shows no added latency.

- **Fold a finished turn into a forged "seal" that expands into what was proved** — FEATURE — value 4 — effort L — risk med — category: receipts
  Why: wild. The README promises "proves it", and the end of a turn is where stop hooks report. Assumption: rows can be made expandable.
  Done when: each completed task leaves one seal listing tests, review verdict, commit and cost, and expanding it shows the evidence.

- **Play back a session as a scrollable illustrated chronicle** — FEATURE — value 3 — effort L — risk low — category: storytelling
  Why: wild. Assumption: the user who publishes reports as artifacts would share a run rendered in the same visual language.
  Done when: one command turns a local transcript into a local HTML page using Sampo tokens, publishing only on request.

- **Give lanes and wake-up messages the same styled voice as the lead terminal** — FEATURE — value 3 — effort M — risk low — category: consistency
  Why: runner lanes and the idle-lead wake line appear in the user's asks. Assumption: these arrive as unstyled injected text that the user reads in tmux or Remote Control.
  Done when: a wake line and a lane-finished notice render as mod rows in the terminal and remain legible as plain text remotely.

Next question: Which exact rows did the user see as off-style (a screenshot or transcript of each), and which of them does the mod API actually allow to be replaced?

Next question: Does the user read these sessions mostly in the local terminal or through Remote Control, where mod styling may not appear at all?
