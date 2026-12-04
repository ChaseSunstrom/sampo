# Brainstorm — lens: simplicity

- **Route the stop-hook summary through the mod's standard row style** — FIX — value 5 — effort S — risk low — category: terminal render
  Why: the request names "ran 3 stop hooks" as unlike the rest of the mod text. Assumption: the mod API exposes this row to a renderer.
  Done when: a render test of that row shows the same glyph, indent and colour tokens as a neighbouring mod row.

- **List every transcript row kind in one table marked styled, native or unreachable** — FIX — value 5 — effort S — risk low — category: render coverage
  Why: "a few other things aren't either" means fixing only the named line leaves more. Candidates to check (assumption): hook errors, compaction notices, interrupts, permission results, background task notices, slash command output.
  Done when: a test fails if a fixture row kind has no table entry, and every "styled" entry has a render assertion.

- **Style unknown rows with one fallback renderer** — FEATURE — value 5 — effort S — risk med — category: render coverage
  Why: assumption: renderers are opt-in per row type, so each new host message appears unstyled. One safe default replaces future one-off fixes and keeps the original text intact.
  Done when: an invented row type renders in mod style with its full text preserved.

- **Collapse all row renderers into one `Row(glyph, label, detail, state)` component** — CLEAN — value 4 — effort M — risk med — category: design system
  Why: inconsistency suggests several paths draw text (assumption). T-0166 already wants the band and pane moved out of `register.tsx`.
  Done when: only one module applies colour or indent to transcript rows, enforced by a source check.

- **Show nothing for successful stop hooks** — FEATURE — value 4 — effort S — risk low — category: noise
  Why: assumption: "ran 3 stop hooks" carries no action when all pass, and the mod can hide it. Blocks and failures stay visible.
  Done when: a passing fixture renders zero rows and a failing one renders the hook name and reason.

- **Merge Sampo's Stop hooks into one dispatcher** — PERFORMANCE — value 3 — effort M — risk med — category: hooks
  Why: assumption: some of the three are Sampo's. One entry means one process start, one timeout and one message. Ward refusals must behave identically.
  Done when: the manifest registers one Stop hook, existing stop tests pass, and `bench_hooks.py` shows no higher p95.

- **Replace hardcoded colours with theme-relative tokens** — FIX — value 3 — effort S — risk low — category: theming
  Why: T-1217 records the pane clashing with a host-painted #262626 background, a related mismatch.
  Done when: no literal colour exists outside the token file, and light and dark pictures pass.

- **Snapshot one real transcript containing every row kind** — FEATURE — value 4 — effort S — risk low — category: testing
  Why: `pictures.test.tsx` exists, yet the user found this by eye. A whole-transcript picture shows mismatches that isolated component tests miss. Redact the capture.
  Done when: removing any one row's renderer turns the picture test red.

- **State once which lines the host won't let a mod restyle** — CLEAN — value 3 — effort S — risk low — category: honesty
  Why: assumption: some rows are drawn outside the mod surface. Documenting them beats fragile ANSI rewriting.
  Done when: the docs list each unreachable row with the host version checked.

- **Fold each turn's end into a single receipt line** — FEATURE — value 4 — effort M — risk med — category: legibility
  Why: wild. One line such as "✓ 3 checks · 1.2s · T-6616" replaces hook, timing and gate chatter, expanding only on failure. Extends T-0795.
  Done when: a normal turn ends with exactly one Sampo-styled status line.

- **Let the mod report its own strangers** — FEATURE — value 3 — effort M — risk med — category: self-repair
  Why: wild. When the fallback renderer fires, store the row kind (no content) so a host update surfaces before the user complains.
  Done when: an unknown fixture creates one deduplicated local record that `sampo doctor` names.

- **Delete most restyling and speak the host's visual language** — CLEAN — value 3 — effort L — risk high — category: subtraction
  Why: wild. Matching the mod to native rows reaches consistency without chasing each host message. Only Sampo's accent glyph would differ. Trade-off: less identity.
  Done when: a side-by-side picture of mod and host rows differs only by the accent, with fewer renderer lines.

- **Derive lane safety from git plus one verdict record** — CLEAN — value 3 — effort M — risk med — category: lane state
  Why: answers the earlier minimum-schema question. Proposed fields: task, branch tip, base, scope, review verdict at tip, gate result at tip, signed verdict and gate. T-6966 shows gate and land disagreeing.
  Done when: a fresh session decides landability from those fields alone, and gate and land share that function.

Next question: Which messages in the terminal does the user never act on, and can each be removed instead of restyled?
Next question: Which rows can a mod actually intercept on the current Claude Code version, and which of the "few other things" did the user see?
