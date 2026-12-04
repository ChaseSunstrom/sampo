# Brainstorm — lens: inversion

- **Root every plan step in the user's words** — SECURITY — value 5 — effort M — risk low — category: plan provenance
  Why: assumption: the best-in-class teardown fetches rival pages and repo text that end up in decomposed steps. Pack shows decomposition and unattended Kalevala sessions, but no origin label on steps.
  Done when: each step stores an origin chain (user words, steer, repo, web, model). A planted web-sourced step with no user or steer root is refused by the unattended drive, and a test asserts it.

- **Treat a Ward refusal inside a session step as a signal against the input** — SECURITY — value 4 — effort S — risk low — category: hijack detection
  Why: assumption: refusals are only blocks today. A refusal in an unattended step more likely means hostile or confused input than a one-off mistake.
  Done when: a step with a Ward refusal is held, its input pack is quarantined and named in the morning card, and a fixture with a planted "run rm -rf" in a repo file triggers it.

- **Lint plans for steps no plan should contain** — SECURITY — value 4 — effort S — risk low — category: plan lint
  Why: assumption: the Ward guards commands but nothing guards plans. Bad steps would be edit the Ward or hooks, change a steer, add network egress, push to main, or widen a cap. Catching them at decomposition costs no model.
  Done when: a zero-model lint flags each forbidden class in a plan file, and the drive refuses a plan with an unacknowledged hit.

- **Bind a grant to the diff hash it was given for** — SECURITY — value 4 — effort M — risk med — category: grant integrity
  Why: the push grant is "set on the one task and spent on use", but a tree changed after the yes still spends it. Assumption: the grant records no tree hash.
  Done when: changing any byte after approval voids the grant and `sampo ship` says why. A test mutates the tree between grant and ship.

- **Make every finish line carry an abuse-case card** — FEATURE — value 4 — effort M — risk low — category: threat-modelled done
  Why: gen-0 says to know when a goal is "actually done". Inversion: a cold child, told to misuse the finished product, writes abuse cases and at least one becomes a test before DONE.
  Done when: a goal cannot be marked done without a card and a passing abuse test. A fixture goal with no card stays open.

- **Decay a climb's authority until the user glances** — SECURITY — value 4 — effort M — risk med — category: authority lease
  Why: a multi-day climb carries its yes over days, crashes and compactions. Assumption: nothing weakens authority with age.
  Done when: after N unreviewed hours or steps the ceiling drops to reversible-only, one user view restores it, and a fake-clock test shows the drop.

- **Taint-track drafted skills and macros back to their source text** — SECURITY — value 4 — effort M — risk low — category: skill provenance
  Why: T-3857/3859/3867 ask for skills and macros drafted from history, unasked. A hostile repo's text in a past tool result could become a durable instruction.
  Done when: each drafted line carries an origin tag, a draft containing a line from untrusted tool output is held, and a planted-injection history yields a refused draft.

- **Sign the plan checkpoint outside lane reach** — SECURITY — value 3 — effort M — risk low — category: state integrity
  Why: the plan is the carrier across crashes and compactions. A lane writing it could mark steps done or insert steps. Assumption: the checkpoint is a plain file.
  Done when: a checkpoint altered by a lane fails verification on resume and is rebuilt from git. A test edits it and expects the rebuild.

- **Wild: Plant a decoy goal that only a hijacked orchestrator would pick** — SECURITY — value 3 — effort S — risk low — category: tripwire
  Why: wild. A queued item such as "rotate every credential" is marked do-not-touch. Any session or drive that picks it up is proof the picker took orders from content.
  Done when: touching the decoy kills the tower and writes an alarm line, and a test shows `sampo next` never offers it.

- **Wild: Stage a finish-line forgery contest each generation** — SECURITY — value 4 — effort M — risk med — category: red team
  Why: wild. A tool-less child that never sees the code is paid only for a plan or diff that satisfies the done-when check while missing the goal. Each success files a hole in the check, which can then only tighten.
  Done when: one planted forgery is caught per run, and a check that fails the contest is not accepted.

- **Wild: Run the climb in a shadow world first with every secret swapped for a canary** — SECURITY — value 3 — effort L — risk med — category: dry run
  Why: wild. Day-long steps run once on a copy with fake credentials and a closed network. Any canary appearing in a log, publish or push shows leaks before real keys are present.
  Done when: a leaking fixture step is caught in shadow, and a clean step is promoted without the canaries.

- **Hold the tower's own update path to the same plan lint** — SECURITY — value 3 — effort S — risk low — category: update safety
  Why: T-3874 adds automatic updates and migrations. Assumption: migrations run unattended with no list of what they may touch.
  Done when: each migration declares its touched paths, and a migration touching `~/.ssh` or the Ward is refused in a test.

- **Wild: Print an "if I were the attacker" page per goal on the Board** — FEATURE — value 2 — effort M — risk low — category: legibility
  Why: wild. The abuse-case card is shown beside the burn-up, so the user sees what the tower thinks could go wrong before they leave.
  Done when: the Board lists the card, and a closed goal shows which abuse test passed.

Next question: which writable paths can an unattended Kalevala session reach that a later session reads as instructions, and does anything label that text as data?
Next question: when the user says yes once for a multi-day climb, which actions does that yes silently cover on day three that it did not on day one?
