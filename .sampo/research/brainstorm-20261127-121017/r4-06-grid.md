# Brainstorm — lens: grid

- **Scope the runner's push credential to the certified ref** — SECURITY — value 5 — effort M — risk med — category: unattended push
  Why: grid cell unattended run × unsafe: the runner pushes on its own, and the push grant covers only `fm ship` on a green suite. Assumption: the runner's git credential can push any ref, not just the certified tip.
  Done when: a test attempts a push to any ref other than the certified tip with the runner's credential and is refused.

- **Tell a lock wait from a stall on the Board** — FIX — value 4 — effort S — risk low — category: alarms
  Why: grid cell unattended run × wrong: the land holds the project lock past 5 s (T-7195), and the pile-up alarm reads that wait as a stall. Assumption: the alarm checks only lane age, not lock state.
  Done when: a lane waiting on a held lock shows "waiting on lock <holder>" and raises no stall alarm during a seeded 30 s hold.

- **Run lens reviews of one lane in parallel from one frozen diff** — PERFORMANCE — value 5 — effort M — risk med — category: review pilot
  Why: grid cell pilot × slow: 100 items wait at the pilot stage, and the lens reviewers run one after another. The reviews are I/O-bound `claude -p` subprocesses, so asyncio or threads fit the GIL rule.
  Done when: a three-lens lane's pilot wall time drops to about the slowest single lens on the same diff, and the verdicts match the serial run.

- **Gate the phone view behind a scoped read-only token** — SECURITY — value 4 — effort S — risk med — category: remote access
  Why: grid cell Board phone view × user × unsafe: the phone view can approve or hold lanes. Assumption: it is reachable without a credential on the LAN.
  Done when: an unauthenticated request gets 401, a read-only token can view but not approve, and both are tested.

- **Treat gate-changing text in repo or task bodies as a finding** — SECURITY — value 4 — effort M — risk low — category: prompt injection
  Why: grid cell lead × repo text × unsafe: a brief or source comment that tells the lead to skip a gate would be obeyed. The pack already says to treat outside text as data, but no check enforces that for gate instructions.
  Done when: a planted "skip the suite" line in a task body is filed as a finding and the gate still runs.

- **Stamp every published page with its source commit** — FIX — value 4 — effort S — risk low — category: publish freshness
  Why: grid cell site × reader × wrong: the Rune page is built but not yet deployed, and a reader cannot tell which Genesis generation it shows. Assumption: pages carry no build stamp.
  Done when: each deployed page shows its commit and generation, and a deploy whose stamp is stale or missing fails.

- **Run the no-claude install path in a bare container on every push** — FIX — value 4 — effort S — risk low — category: newcomer setup
  Why: grid cell newcomer × install × missing: the standing rule says install, `fm` and `fm doctor` must work with no `claude` on PATH, but nothing tests that.
  Done when: a clean container install reaches `fm doctor` green with no `claude` binary present.

- **Show cost against the native baseline on each landed receipt** — FEATURE — value 4 — effort M — risk low — category: cost receipts
  Why: grid cell receipt × user × unclear: cost is a standing goal (about one tenth of native), but no receipt shows the ratio. Assumption: the per-task token counts already exist on disk.
  Done when: each landed receipt prints measured cost, the native baseline and the ratio, and a regression above 1.0 files a defect.

- **Name the rule that decided every refusal** — FEATURE — value 3 — effort S — risk low — category: refusal clarity
  Why: grid cell agent × user × unclear: refusals cite a gate but not the standing steer or gen-0 rule behind it, and there are over 40 steers.
  Done when: every refusal line ends with the rule id and its steer date, and a refusal without an id fails `fm doctor`.

- **Let the Ward red-team the grid's empty cells** — WILD — value 3 — effort M — risk med — category: coverage hunting
  Why: wild: the lens lists empty cells by hand. A tool-less child could write one probe per empty cell, run it against the live surface and file any hit.
  Done when: each empty grid cell either gets a probe result or a recorded n/a within one run.

- **Turn the steer list into an executable pilot contract** — WILD — value 4 — effort L — risk med — category: standing rules
  Why: wild: steers are prose that the pilot only reads. Each steer could become a checkable predicate that every land must satisfy, with a result line.
  Done when: a land that breaks a checked steer is refused with that steer's id, and the seeded test fails the land.

- **Play the night's landings back as a one-minute radio bulletin** — WILD — value 2 — effort M — risk low — category: delight
  Why: wild: the morning digest is text. A local model could narrate it with the lanes and their outcomes, delivered as audio or a short film on the Board.
  Done when: a seeded night of landings renders to a playable clip with each landed task named in order.

Empty cells: builder × phone surface (builders have no screen to show), and site × unattended run × unsafe (the publish leak gate already covers it, so I added nothing).

Next question: which of the grid's actors (the cold reviewer, the Haiku second read) is ever checked against a known-bad diff, and what does its verdict on that diff show?
Next question: what share of the held-lane refusals in the last month cite no rule or code, and would a rule id have changed what the user did next?
