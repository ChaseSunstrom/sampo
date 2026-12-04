# Brainstorm — lens: reliability

- **Fall back to the native row when a Sampo renderer throws** — FIX — value 5 — effort S — risk low — category: reliability
  Why: assumption: a throwing renderer can blank a row or break the transcript. This covers known rows that fail, not just unknown ones.
  Done when: a test forces each registered renderer to throw, and the original text still appears while later rows render normally.

- **Prove restyling never loses failure text** — FIX — value 5 — effort M — risk low — category: ui
  Why: assumption: a compact "3 stop hooks" row could truncate or hide a blocker's reason, exit code or stderr.
  Done when: a property test over long, multiline, ANSI and Unicode hook errors finds every error visible or reachable by expanding, at 40 and 200 columns.

- **Show "unknown" unless success is proven** — FIX — value 5 — effort S — risk low — category: reliability
  Why: assumption: the host's summary may omit per-hook results. Missing, cancelled, timed-out or interrupted hooks must never look passed.
  Done when: fixtures for each of those states, plus an absent status field, render none with the success glyph or colour.

- **Detect a mod that silently didn't load or only half loaded** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: native-looking rows are the reported symptom. Assumption: load or registration failure looks identical to a missing renderer.
  Done when: with one registration deliberately broken, `fm doctor` and one session notice name the missing row type and the running mod version.

- **Prevent old and new UI plugins from double-registering** — FIX — value 4 — effort S — risk med — category: reliability
  Why: the rename keeps `foreman-ui` as a shim depending on `sampo-ui`. Assumption: stale installs could register twice or mix versions.
  Done when: tests with old-only, new-only, both and stale-shim installs each yield exactly one renderer per row, from one version.

- **Keep rendering identical across resume, compaction, rewind and resize** — FIX — value 4 — effort M — risk low — category: reliability
  Why: assumption: renderers relying on in-memory state or event order restyle live rows but lose restored ones.
  Done when: one fixture rendered live, resumed, compacted and resized back produces matching cells for every surviving row.

- **Fuzz row inputs with malformed and future-shaped data** — FIX — value 4 — effort S — risk low — category: testing
  Why: Claude Code can change fields, and the existing mod tests (`mods/sampo-ui/tests`) are assumed to use well-formed inputs.
  Done when: a seeded fuzz run with missing, extra, null, huge and escape-sequence fields has no throw and emits no raw control codes.

- **Soak the transcript renderer on a very long session** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Why: assumption: unattended runs create thousands of rows, and per-row scans or animation timers accumulate.
  Done when: a 10,000-row replay stays within a recorded per-row time and memory budget, with no timers left for finished rows.

- **Add a display-only safe mode with per-row switches** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: assumption: a bad restyle currently requires disabling the whole mod. A renderer that fails repeatedly should trip its own switch.
  Done when: three forced failures disable only that renderer with one notice, and all hook guards still refuse the same fixtures.

- **Turn each rendering failure into a local replay fixture** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: the user had to report this by hand. Row shape and error are enough to reproduce it without keeping private content.
  Done when: a forced failure writes one deduplicated, redacted fixture locally, and replaying it reproduces the failure.

- **Name the hung stop hook while it is still running** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: assumption: the mod can observe Sampo's own hook starts. A post-run summary doesn't help during a stall.
  Done when: a sleeping Sampo hook appears by name with elapsed time past a threshold, then resolves to timed out; if the host can't support it, that limit is recorded.

- **Canary the next Claude Code release before the owner upgrades** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: wild. Assumption: new releases can be installed in an isolated directory and driven in a pty with a local or stub model, respecting the benchmark ban.
  Done when: a candidate release gets a per-row pass/fail report without touching the installed one or calling Claude models.

- **Shadow-render new versions against live rows before switching** — FEATURE — value 3 — effort L — risk med — category: reliability
  Why: wild. Real row shapes exceed fixtures, so a candidate mod renders invisibly and earns promotion.
  Done when: a candidate that throws or drops text on any live row is held back, with the visible output unchanged.

- **Have an independent witness check that the screen tells the truth** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: wild. Styled counts and badges can drift from events. A separate parser compares captured cells with the transcript's ground truth.
  Done when: seeding "2 hooks, passed" against a record of 3 with one blocked makes the witness report both mismatches.

Next question: Which rendering facts (hook name, status, duration, start event) does the host actually expose to a mod for each row type, and which would Sampo be guessing?
Next question: When the mod last stopped styling a row, was the cause a missing renderer, a load failure, a stale installed version or a host change?
