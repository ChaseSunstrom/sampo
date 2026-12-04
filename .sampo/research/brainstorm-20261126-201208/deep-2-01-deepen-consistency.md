# Brainstorm — lens: deepen: consistency

- **Restyle every native system row through one row frame** — FIX — value 5 — effort M — risk med — category: consistency
  Why: "ran 3 stop hooks … is not rendered like the rest … and a few other things aren't either". Cover hook summaries and errors, compaction, interrupts, denials, background-task notices, API retries and slash-command output. Assumption: the mod API can intercept these.
  Done when: a fixture transcript with each kind renders them all with the Sampo gutter, glyph and tokens.

- **Fail tests on any unclassified row kind** — FEATURE — value 5 — effort M — risk low — category: coverage
  Why: the user found the gaps by eye, and "a few other things" means nobody has a list. Build it from message types and subtypes in redacted transcripts, each marked styled, intentionally native or unreachable (with reason).
  Done when: adding an unknown subtype to the fixture turns the UI suite red and names it.

- **Turn "Ran 3 stop hooks" into a forge receipt** — FEATURE — value 4 — effort M — risk low — category: legibility
  Why: matching the style alone leaves an empty message; T-0795 asks for plain receipts. Show one line with each hook's outcome and time, expandable, with blockers surfaced. Assumption: per-hook data reaches the renderer.
  Done when: one passing, one blocking and one crashed hook give three distinct states without opening raw output.

- **Send all Sampo hook text through one voice formatter** — CLEAN — value 4 — effort M — risk med — category: voice
  Why: where Claude Code draws the row itself, the wording is what Sampo can control. Set each hook's `statusMessage`, and give block reasons, warnings and nudges one grammar: what happened, why, next step.
  Done when: a test rejects any hook entry lacking a status message or emitting text outside the formatter.

- **Give unreachable surfaces a deliberate fallback** — FIX — value 4 — effort S — risk low — category: fallback
  Why: assumption: some rows and dialogs can't be repainted. Place a styled companion line or band state beside them, never duplicating content, and document the limit.
  Done when: every "unreachable" entry names its fallback or says why none is useful.

- **Compare real terminal captures against goldens** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: T-1217 (painted #262626) and this report are visible only in a real terminal; component tests can miss both. Drive a scripted session in tmux and capture ANSI cells.
  Done when: a row drawn with an off-token colour or wrong gutter fails with its row and column.

- **Detect new row kinds after Claude Code updates** — FEATURE — value 4 — effort S — risk low — category: drift
  Why: assumption: host releases add or reshape rows. The mod records only the unknown type's name locally, and `sampo doctor` reports it with the host version.
  Done when: an injected unknown row produces one doctor finding containing no message content.

- **Hold consistency across terminal conditions** — FIX — value 3 — effort M — risk low — category: adaptivity
  Why: assumption: light themes, 256-colour, NO_COLOR, narrow widths, tmux and Remote Control degrade rows differently.
  Done when: the row gallery passes at 40 and 120 columns in dark, light and no-colour modes without clipping or invisible text.

- **Add `sampo ui gallery` showing every row and state** — FEATURE — value 3 — effort S — risk low — category: design system
  Why: wild. A living style sheet lets the user spot odd rows at once and gives builders one reference, plus a shareable picture.
  Done when: one command renders every classified kind from the same renderers the session uses.

- **Strike the anvil while hooks run** — FEATURE — value 3 — effort M — risk med — category: motion
  Why: wild; builds on the steer that heat means "running now". Each hook is an ingot that glows, then cools to pass or cracks on failure. Assumption: live progress is observable. Include reduced motion.
  Done when: the row changes state per hook, settles to a static receipt and adds no measurable hook latency.

- **Let Sampo repair its own visual gaps** — FEATURE — value 4 — effort L — risk med — category: self-healing
  Why: wild. An unknown row files a task with a content-free shape fixture; a lane writes the renderer and proves it by capture, so the user never reports the next one. Respect the hold on self-filed work.
  Done when: a synthetic new kind goes from detection to a reviewed branch with a passing golden, unprompted.

- **Have a local vision model hunt the odd row out** — FEATURE — value 3 — effort L — risk med — category: visual review
  Why: wild; goldens only check anticipated cases. Show a local model gallery and session screenshots and ask what looks foreign, keeping to the local-models-only benchmark steer. Assumption: a suitable local model exists.
  Done when: it flags a planted unstyled row in at least 8 of 10 captures with at most one false alarm.

- **Carry the row grammar to every surface** — FEATURE — value 3 — effort L — risk med — category: cross-surface
  Why: beyond shared colours, one event schema (kind, state, glyph, verb) should drive terminal, Board, notifications and wake-up messages.
  Done when: one blocked-hook event shows the same state name and glyph on terminal and Board from one definition.

- **Fall back to fully native when a renderer breaks** — FIX — value 3 — effort S — risk low — category: resilience
  Why: assumption: a renderer error or host mismatch could leave blank or half-styled rows. Preserve the original text and record the failure.
  Done when: a forced renderer exception shows the complete native row and one doctor finding.

Next question: Which exact rows in the user's own recent sessions look foreign, and which of them does the Claude Code mod API let a plugin repaint on the installed version?

Next question: When styling and information conflict (collapsed hook output, compacted notices), what must always stay visible without expanding?
