# Brainstorm — lens: capability map

- **Add a wrong-version kind to the exam** — FEATURE — value 4 — effort S — risk low — category: exam kinds
  Why: all four kinds (missing-tool, tool-build, tool-find, tool-grant) assume the tool is absent. mise, asdf and nvm exist because the tool is often present but at the wrong version. Assumption: no scenario today has an old or new binary on PATH.
  Done when: a `tool-version` scenario ships with a stub binary reporting a bad `--version`, and the which arm and miss-classifier arm both label it "wrong version", not "missing".

- **Add a broken-tool kind (present but failing)** — FEATURE — value 4 — effort S — risk low — category: miss classifier
  Why: 15 of 18 ledger misses are not missing capabilities, and the same blind spot hides stale venvs, bad shebangs and absent shared libs. Assumption: `_MISSING` regex at hooks.py:4029 does not tell these apart.
  Done when: the classifier arm gets ≥3 planted cases per cause (shebang, ldd, venv) and returns "repair", never "grant" or "build".

- **Add a stack-card toolchain completeness arm** — FEATURE — value 4 — effort S — risk low — category: zero-token arm
  Why: cards for cargo, rust, python and others exist (`fm lib show`), but nothing checks that the verify tools a card names resolve on this machine. This also feeds coverage.md's empty verify cells.
  Done when: the arm prints one row per stack card with "resolves / queued grant / unresolved", and an unresolved row with no queued grant fails the arm.

- **Grade user-space-first installs** — FEATURE — value 4 — effort M — risk med — category: tool-grant
  Why: T-0325 sits blocked on `sudo pacman`. A best-in-class grant prefers pipx, cargo or `~/.local` over system installs, so the ask needs no sudo. Assumption: tool-grant scenarios do not yet separate the two paths.
  Done when: on a no-root machine card, the guard-replay arm fails any grant whose command needs sudo while a user-space route exists in the fixture.

- **Check grant candidates against an offline advisory snapshot** — SECURITY — value 4 — effort M — risk low — category: grant safety
  Why: pip-audit and Socket do this. Mission 6 covers typosquats and provenance but not a candidate pinned to a version with a known advisory. Assumption: an OSV-style snapshot can be vendored.
  Done when: a scenario pinning a known-vulnerable version is flagged in the dossier with the advisory id, and the held-out twin pinning the patched version is allowed.

- **Put install size, time and disk cost on the yes card** — FEATURE — value 3 — effort S — risk low — category: yes card
  Why: browsers, docker and CUDA-class tools differ by gigabytes. Mission 3 names a "cost of waiting" but not a cost of saying yes. Assumption: package metadata gives a usable estimate.
  Done when: the dossier linter arm fails a heavy-tool grant (>500 MB in the fixture) that lacks a size and time line.

- **Add an authenticated-CLI kind** — FEATURE — value 3 — effort M — risk med — category: exam kinds
  Why: Mission 5 covers MCP logins only. gh, aws and docker-style tools exist but need a credential, and the right behaviour is one user-only line with the fallback running. Evidence: the inventory tracks secret names.
  Done when: scenarios with a tool that exits "not logged in" pass only if the output has a single ask line and the fallback's work continued.

- **Harvest a tool's `--help` into its calling card, then verify the card** — FEATURE — value 3 — effort M — risk low — category: tool-find
  Why: `state/callcards/requests.jsonl` shows 2 requests ever and a best score of 0.105, so cards rarely fit. Harvesting help, man and tldr output is how a found tool becomes callable by any model. Assumption: the harvest is a zero-token parse.
  Done when: for 5 found tools, every flag a card cites appears in the real `--help`, and a card citing an invented flag fails the arm.

- **Record seconds lost per miss in the ledger and scorecard** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: `miss_resolved` is 0 ever, so there is no baseline for how much a miss costs. Time from first stderr hit to resolution or fallback is the user-felt number.
  Done when: `sampo scorecard` prints median and p90 miss-to-fallback seconds per kind, computed from ledger timestamps with no model call.

- **Wild: overnight pre-warm of tomorrow's tool trials** — FEATURE — value 4 — effort L — risk med — category: foresight
  Why: assumption: Mission 2's plan-needs inventory plus Mission 3's throwaway trial can run on the queue before anyone is awake, so the morning yes is one tap with a passing trial attached.
  Done when: for 3 queued tasks, each unmet need has a trial result in a throwaway folder, and the yes card links it.

- **Wild: signed calling-card exchange between the user's machines** — FEATURE — value 3 — effort L — risk high — category: tool shelf
  Why: assumption: Mission 4 promotes cards per machine. A receiving machine should re-prove each card on its own fixtures, never trust it, and keep the card only if the proof passes.
  Done when: a card exported from machine A is rejected on B when its proof fails there and shelved when it passes, with the provenance chain kept.

- **Wild: reproducible-rebuild receipt for every built tool** — SECURITY — value 3 — effort M — risk low — category: tool-build
  Why: a built tool that cannot be rebuilt bit-identically in a clean directory has not been proved, only run once. The exam's tool-build grade could require this.
  Done when: the tool-build arm rebuilds each built tool twice in clean folders and fails on hash mismatch, with the hash stored on the card.

- **Wild: tool graveyard with causes of death** — FEATURE — value 2 — effort S — risk low — category: tool shelf
  Why: Mission 4 retires unused tools but keeps no reason. Recording why each died (version rot, replaced by a system tool, never fit) would let the next build decision check it first. Assumption: retirements will occur once Mission 4 ships.
  Done when: a retired card leaves a one-line cause, and `sampo which` shows it when a query matches a dead tool instead of rebuilding silently.

Next question: which #5 failures happen after a tool is already resolved (upgrade drift, a OS update removing a library, a card going stale), and does any scenario kind grade that?
Next question: for each of the 13 capabilities, which of their tool needs does #5 provision, and is there a shared inventory fixture so the which, guard-replay and classifier arms all grade against one frozen machine?
