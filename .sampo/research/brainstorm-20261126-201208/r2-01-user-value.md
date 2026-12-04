# Brainstorm — lens: user value

- **Sweep the whole class when one instance is reported** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: "and a few other things aren't either" leaves the user's examples unfinished; "What earlier brainstorms missed" also shows asks they had to make themselves. A report should become a named class, a sibling search across all surfaces, and a found/fixed/can't-fix list.
  Done when: a fixture complaint naming one unstyled row yields a brief listing at least two other planted instances, and the close-out gives each a verdict.

- **Pin a "waiting on you" line that appears only when true** — FEATURE — value 5 — effort S — risk low — category: attention
  Why: the standing rules forbid mid-run prompts and push user-only grants to the final report; several open tasks are blocked (T-0325 needs sudo). Assumption: the user can miss them for hours.
  Done when: filing a user-only blocker shows one row with its exact command or yes/no, without pausing work; resolving it removes the row.

- **Greet a returning user with what changed since their last message** — FEATURE — value 5 — effort M — risk low — category: recap
  Why: unattended queue running, 16-wide runs and "never waits forever" imply long absences. Assumption: they now reconstruct state by scrolling.
  Done when: after an idle gap in a fixture, the next screen shows asks landed, stalled and waiting in at most eight lines, built without a model call.

- **Answer "where's my ask?" from a few remembered words** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: asks get batched, split, merged as duplicates and dropped (see the dropped list), and finished lanes have stalled unseen.
  Done when: `sampo where "stop hooks"` returns the original words, current stage, successor tasks, any drop reason and the next actor, including after a split.

- **Lead every row and receipt with the user's words, not task ids** — FEATURE — value 4 — effort S — risk low — category: readability
  Why: commits and open work read as "T-6313"; the Board already shows the "words asked". Assumption: ids mean little to the user at a glance.
  Done when: each mod row that names a task also shows a short quote of its ask at 80 columns.

- **Apply rendering fixes to the running session** — FEATURE — value 4 — effort M — risk med — category: delivery
  Why: assumption: long-lived lead sessions keep old mod code, so a landed fix looks unfixed. If the host can't hot-reload, say so with the one command needed.
  Done when: after a renderer change lands, a live session either shows it or prints one "reload to see T-6616" row.

- **Turn the user's taste corrections into a visual contract** — FEATURE — value 4 — effort M — risk low — category: design memory
  Why: repeated look steers ("never a pasted object", one fused world, wild moonshots) and now terminal consistency. These should bind every new surface automatically, as steers become checks.
  Done when: a new mod component using an off-token colour or a raw unframed string fails a check that quotes the steer it breaks.

- **Make styled rows copy out as clean, reportable text** — FIX — value 3 — effort S — risk low — category: usability
  Why: this request arrived as retyped row text. Assumption: borders and glyphs pollute pasted output.
  Done when: `sampo last --copy` yields plain text of the last turn's rows with task ids and no box characters or escapes.

- **Show the time hooks cost and file the worst offender** — PERFORMANCE — value 3 — effort M — risk low — category: speed
  Why: three stop hooks run per turn; `bench_hooks.py` is a gate, and lanes couldn't measure latency (T-6181). Real sessions can.
  Done when: a daily summary names total hook wait and the slowest hook, and a threshold breach captures one task.

- **Offer "take that back" on every landed ask** — FEATURE — value 5 — effort L — risk med — category: control
  Why: pushes to main are granted without asking, and trunk has gone red. Easy reversal is what makes autonomy comfortable; it also tests the unanswered optimistic-merge cost question.
  Done when: one command on a fixture landing prepares a revert of that ask and its dependents, runs the gate, and shows what would be lost before shipping.

- **Give each ask a thread you can follow across every surface** — FEATURE — value 4 — effort M — risk low — category: wild
  Why: wild. A small sigil and colour (plus text label) follows one request through terminal rows, lanes, merge train, Board and release note.
  Done when: one fixture ask carries the same mark on all five surfaces.

- **Let a local model narrate "what just happened?" on demand** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: wild. Local-models-first (T-5770) makes questions about any row free and private, without spending the lead's context.
  Done when: asking about a blocked-hook row returns a three-line answer citing its log lines, with no Claude call.

- **Hand the user a replayable trailer of each big win** — FEATURE — value 3 — effort L — risk med — category: wild
  Why: wild. They have reports published as artifacts; a 20-second terminal-cast of ask, lanes, gate and result is something they can show people. Redact first, and publish only under an existing grant.
  Done when: a finished fixture milestone produces a local redacted recording that plays offline.

- **Teach rows which ones you actually care about** — FEATURE — value 3 — effort L — risk med — category: wild
  Why: wild; assumption: attention varies. Rows the user expands or complains about get promoted, ignored ones fold; blockers never fold, and every change is listed and reversible.
  Done when: repeated expansion of one row type in a fixture raises its default detail, and `reset` restores it.

Next question: When the user spots something wrong on screen, what were they trying to learn at that moment, and could one line have told them?

Next question: How long does a landed fix take to become visible in the user's own running session, and what blocks it?
