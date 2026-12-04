# Brainstorm — lens: simplicity

- **Generate every colour and glyph from one token file** — CLEAN — value 4 — effort M — risk low — category: design tokens
  Why: the stop-hook row and "a few other things" look foreign, and T-1217 reports a pane background mismatch. Assumption: the mod, CLI and web Board each define styles separately.
  Done when: changing one token changes the mod, CLI and Board, and a test rejects colour literals elsewhere.

- **Silence successful Sampo hooks at the source** — FIX — value 4 — effort S — risk med — category: hook output
  Why: text never emitted needs no renderer. Assumption: Claude Code lets a successful hook suppress its output, but may still print the host's "Ran N stop hooks" row, so verify that first.
  Done when: a clean turn captured without the mod contains no Sampo-authored hook text, while a blocking hook still shows its reason.

- **Retire hooks that never change an outcome** — CLEAN — value 4 — effort M — risk med — category: hooks
  Why: three stop hooks run per turn, and the lean rule (T-2503) files subtraction for growth measured with no gain. Assumption: per-hook block and change counts can be recorded. Safety guards are exempt.
  Done when: doctor lists each hook's runs, effects and latency, and a measured no-effect hook gets a removal task.

- **Compile the standing steers into one current rule sheet** — CLEAN — value 5 — effort M — risk med — category: rules
  Why: exam, tower and pacing steers amend one another (2026-11-01 exam cadence, long-run pause, 2026-11-26 Claude-benchmark ban), so sessions must reconcile history.
  Done when: each superseded clause links to its replacement, original words stay verbatim, and sessions load only effective rules.

- **Say everything in the terminal in plain words** — FIX — value 4 — effort M — risk low — category: wording
  Why: tower, Ward, moon, lane, train and andon vocabulary appears across the project. Assumption: some reaches routine output unexplained. Themed names can stay on the site.
  Done when: a lint over user-facing strings allows only a short glossary of terms, each message stating what happened and any needed action.

- **Offer one verbosity dial with a quiet default** — FEATURE — value 3 — effort S — risk low — category: settings
  Why: assumption: band, pane, rows and hooks decide separately how much to show.
  Done when: one setting with quiet, normal and full controls all four, and quiet shows only blocks, asks and finished work.

- **Remove interface panels nobody opens** — CLEAN — value 3 — effort M — risk med — category: surfaces
  Why: the Board has nine panels beside a band and pane; each is more to theme and test (T-0166, T-1217). Assumption: opens can be counted locally.
  Done when: a local usage report exists, and each unopened panel is folded away by default after a set period.

- **Show five everyday commands first** — FEATURE — value 3 — effort S — risk low — category: CLI
  Why: assumption: the many verbs (run, smith, ward, genesis, exam, decide, card) all compete in help. Every old name keeps working.
  Done when: bare `sampo` fits one screen and `sampo help --all` lists the rest.

- **Keep run state out of the code map** — PERFORMANCE — value 4 — effort M — risk med — category: repository
  Why: research, task and archive state account for about 6,400 of 9,872 mapped files.
  Done when: default search, map and lane worktrees exclude archived state, history remains retrievable, and map time is lower in a before-and-after run.

- **Archive the stopped design directions** — CLEAN — value 2 — effort S — risk low — category: design
  Why: the user picked 12-forge-illustrated and said 11-forge-photoreal stops. Assumption: its files remain in the tree.
  Done when: one live theme directory is referenced by builds, with a tag preserving the others.

- **Make every UI fix pay for itself in deleted code** — FEATURE — value 3 — effort S — risk low — category: ratchet
  Why: wild. Piecemeal row styling likely produced the stragglers (assumption).
  Done when: a gate reports renderer count and lines per UI change, and growth requires a recorded reason.

- **Run a subtraction twin that proves features unnecessary** — FEATURE — value 4 — effort L — risk med — category: pruning
  Why: wild. A lane disables one capability, replays zero-token or local-model scenarios, and reports what got worse, respecting the Claude-benchmark ban. Protected guards are excluded, and removal follows the standing proof rule.
  Done when: one capability gets a with/without scorecard and a keep, merge or remove proposal.

- **Make Sampo disappear until it has something to say** — FEATURE — value 4 — effort L — risk med — category: ambient UX
  Why: wild. The complaint is about seams between Sampo and host, so a mode with no band, pane or restyling, only one native-looking line for blocks and results, removes them.
  Done when: a clean ten-turn session adds at most one Sampo line, and blocked work is still unmistakable.

- **Fit the whole product's behaviour on one generated page** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: wild. Assumption: MASTER.md, steers and hooks together exceed what anyone can hold in their head. Generate "what runs, when, and what it may print" from the code.
  Done when: every registered hook appears with trigger, output and off switch, and drift fails a test.

Next question: Which "other things" did the user see unstyled, and are they host rows, Sampo hook text or the mod's own output, since each calls for deletion, silence or styling?

Next question: Which surfaces, hooks and verbs has the user actually used in the last month, and what would they miss if each vanished?
