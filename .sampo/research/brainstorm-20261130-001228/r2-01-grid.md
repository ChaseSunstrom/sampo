# Brainstorm — lens: grid

- **Diff headless and plugin runs on the same ask** — FEATURE — value 4 — effort M — risk low — category: parity
  Why: The pack requires every feature to work in both the Claude Code plugin and headless runs, but nothing checks that the two agree. Grid cell: headless run × lead × wrong. Assumption: the two surfaces can share one verdict record format.
  Done when: one ask run on both surfaces writes the same verdict fields, or a diff names the first field that differs.

- **Give reviewers the raw test log, not the builder's summary** — FIX — value 4 — effort S — risk low — category: review truth
  Why: 913 of 941 fix rounds ran no test, and builder reports often fail to return or omit close fields. Grid cell: reviewer × builder × wrong.
  Done when: a review prompt for a lane with a failing test contains that test's failure line verbatim.

- **Show the quoted offending line on every cold-read FAIL** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: Cold-read FAILs need a quoted line to count, but the Board only shows the verdict. Grid cell: Board × reviewer × unclear. Assumption: the quote is already stored in the cold-read record.
  Done when: each FAIL row on the Board displays the quoted line and its gen-0 rule id.

- **Show every live grant on the Board with its expiry and a revoke button** — SECURITY — value 4 — effort M — risk low — category: approvals
  Why: The push grant is spent on use and the user already gives standing approvals, but there's no single view of what is still authorised. Grid cell: Board × user × unsafe.
  Done when: revoking a grant on the Board makes the next `fm ship` refuse and name that grant.

- **Tag every unattended decision with the steer rule it obeys** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: Standing rules now govern unattended runs, but decision logs don't say which rule justified each choice. Grid cell: unattended run × agent × unclear.
  Done when: `fm log` shows a rule id for each decision, and a decision with no rule id is flagged.

- **Explain a missing verb by mapping the sentence to its nearest session path** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: 1,868 refused commands in 323 sessions came from lead agents guessing verbs, such as "T-5731 is a builder's task". Grid cell: fm CLI × lead × missing.
  Done when: an unrecognised sentence prints the closest verb and the session path that calls it.

- **Start the builder from the brief's first draft and cancel on edit** — PERFORMANCE — value 3 — effort M — risk med — category: speed
  Why: The median wait before a lane exists is 19.8 h, and builders are the largest cost after the lead. Assumption: many briefs change only in wording after approval. Grid cell: Claude Code plugin × builder × slow.
  Done when: in a replayed pilot, time from brief approval to builder start drops by at least half, and no lane runs against a superseded brief.

- **Print the one next command after install, based on what is on PATH** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: Installs without `claude` on PATH have no guided next step, and the docs say Foreman must work there. Grid cell: install path × stranger × unclear.
  Done when: installing in a bare container with no `claude` prints exactly one runnable command and exits 0.

- **Put a live proof on the site's first screen** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: The illustrated site explains Sampo, but nothing on the first screen shows a real landing. Grid cell: web site × visitor × unclear. Assumption: visitors judge the claim from the first screen.
  Done when: the first screen shows one real landed task id and its time, read from the published `site/genesis` data.

- **Wild: Race Claude and a rival agent on one brief in sealed worktrees** — FEATURE — value 2 — effort L — risk high — category: agents
  Why: Wild: the surfaces already run several agents, but none compete on the same brief. Assumption: a rival's first-pass rate can be measured on the same footprint. Grid cell: every surface × agent × wrong.
  Done when: one brief produces two sealed lanes, and only the cheaper lane that passes its gates is landed.

- **Wild: Put a live landing badge in the repo README** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: Wild: a repo's README is the first surface a stranger sees, and it currently shows no evidence of the pipeline working. Grid cell: README × visitor × unclear.
  Done when: the badge shows the last landed time from the runner's public ref and updates within an hour of a landing.

- **Wild: Print the morning grid as a card with a QR code** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: Wild: the grid of cells is the pack's main status view, and nothing puts it on paper or in a physical place. Grid cell: printed card × user × slow (the user must open a browser to see status).
  Done when: `fm grid print` emits a one-page card showing each cell's state and a QR code linking to the Board page.

Empty cells: web Board × agent × missing (agents don't read the Board, which is for the user), and installer × stranger × slow (install time isn't measured yet, so there's no baseline to improve). The unsafe cells for unattended runs are mostly covered by the existing push and publish ideas, so I didn't repeat them.

Next question: Which unattended decisions have no steer rule today, and how many of the 4,730 gate refusals were cases the rule set would have answered?
