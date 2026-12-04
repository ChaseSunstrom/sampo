# Brainstorm — lens: reliability

- **Inventory every transcript row type and style each or declare it native** — FIX — value 5 — effort M — risk low — category: render coverage
  Why: "ran 3 stop hooks" and "a few other things" render unlike the mod's text. Assumption: the mod styles rows by type, so unlisted types fall through.
  Done when: a table-driven test renders each recorded row type (hook summary, hook error, interrupt, compaction, queued message, background task notice, permission denial) and fails on any without a style or a recorded "host-owned" reason.

- **Spike which unstyled rows the mod API can reach** — FIX — value 5 — effort S — risk low — category: host limits
  Why: assumption: some lines may be painted by Claude Code outside any mod hook, as T-1217's host-painted pane background suggests.
  Done when: each reported row is marked overridable, replaceable or unreachable, with a captured ANSI sample, and the user is told which cannot change.

- **Render unknown rows with a safe themed fallback** — FIX — value 5 — effort S — risk med — category: graceful degradation
  Why: new Claude Code row types would otherwise recreate this bug. A fallback must keep the original text, errors included.
  Done when: a synthetic unknown row renders in the mod's style with identical text, and a renderer that throws yields the native row.

- **Replay real transcripts as render fixtures** — FEATURE — value 5 — effort M — risk low — category: testing
  Why: `pictures.test.tsx` and the UI tests exist, yet the user found the mismatch first. Assumption: fixtures are hand-written.
  Done when: redacted rows from real session logs, including a three-stop-hook turn, replay in CI and are compared with approved snapshots.

- **Assert terminal cells in a live pty smoke test** — FEATURE — value 4 — effort M — risk med — category: end-to-end
  Why: component tests cannot see host-painted rows; T-1217 was identified by raw color codes.
  Done when: a scripted session with a stub model and three stop hooks runs in a pty, and a check fails if that row's glyph, indent or color differs from the theme.

- **Detect Claude Code updates that break rendering** — FEATURE — value 4 — effort S — risk low — category: version drift
  Why: assumption: the mod depends on host internals that change between releases.
  Done when: the first session on a new version runs the render fixtures, and `sampo doctor` names the version and each unmatched row.

- **Count fallthrough rows locally** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: "a few other things" means the user is the detector today.
  Done when: each unmatched row type is logged once per version, with type only and no content, and listed by `sampo doctor`.

- **Check narrow widths, light theme, resize and resume** — FIX — value 3 — effort M — risk low — category: render states
  Why: assumption: restyled rows can differ between live streaming, resumed history and expanded (ctrl+o) views.
  Done when: the hook row matches across live, resumed and expanded views at 60 and 160 columns in both themes.

- **Fold stop hooks into one honest status line** — FEATURE — value 4 — effort M — risk med — category: hook clarity
  Why: a bare count says nothing about which hooks ran or failed. Assumption: names and outcomes are available to the mod.
  Done when: the line shows count, duration and any blocking or failed hook by name, and a failure is never collapsed.

- **Reject lane state that is stale at the tip** — FIX — value 3 — effort M — risk med — category: lane state
  Why: answers the lane-schema question; T-6966 stalled on disagreeing gate/land state. Assumed minimum: task, base SHA, tip SHA, verdict with its SHA, owner, signed by the session of record.
  Done when: a fresh session reaches the same gate and land answer from that record alone, and a moved tip invalidates the verdict.

- **Tag each review round with its cause** — FEATURE — value 3 — effort S — risk low — category: review metrics
  Why: the open question on drift, stale state and conflicts versus design findings is unmeasured in the pack.
  Done when: outcomes report the share of rounds per cause.

- **Let the mod heal its own rendering gaps** — FEATURE — value 4 — effort L — risk med — category: self-repair
  Why: wild; builds on the fallthrough log and the standing rule that Sampo does work unprompted.
  Done when: a new unmatched row type files a task with a redacted fixture, and a lane returns a red-then-green renderer for review.

- **Ship a render mirror that photographs every row** — FEATURE — value 3 — effort L — risk low — category: visual QA
  Why: wild; the user judges look closely (published picks and renders).
  Done when: one command produces a page showing each row type as actually painted, native beside styled, with differences from the last version highlighted.

- **Chaos-test the interface with hostile hooks** — FEATURE — value 3 — effort M — risk low — category: fault injection
  Why: wild; assumption: slow, noisy or crashing hooks can garble rows.
  Done when: hooks emitting ANSI codes, 10,000 lines, timeouts and non-zero exits leave the transcript readable, with every failure visible.

Next question: Which exact other lines did the user see unstyled, on which Claude Code version, theme and view (live, resumed or expanded)?
Next question: Which transcript elements can a Claude Code mod not restyle at all, and what should Sampo show beside them?
