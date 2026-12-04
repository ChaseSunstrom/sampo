# Brainstorm — lens: proof receipts: evidence that survives audit and replay

- **Give every receipt a one-screen format** — FEATURE — value 5 — effort M — risk low — category: proof format
  Why: assumption: proofs are scattered across `sampo task prove`, ledgers, `prove --infra` output and close notes, with no single shape a stranger can read. The request wants "unprovable things labelled unproven".
  Done when: `sampo receipt show T-xxxx` prints claim, method, tree hash, environment fingerprint, raw artifact paths and verdict (`proven`, `unproven` or `inconclusive`) in at most 40 lines. A schema test rejects a receipt with no verdict class.

- **Verify a receipt without the original runner** — FEATURE — value 5 — effort M — risk med — category: replay
  Why: assumption: a receipt that can only be trusted is not an audit trail. A verifier that re-runs the cheap deterministic part against the current tree is.
  Done when: `sampo receipt verify T-xxxx` returns one of `holds`, `drifted` (naming the changed cited file) or `not replayable` (with the reason). A fixture test covers all three.

- **Prove infra on the resolved config, not the source file** — FIX — value 4 — effort S — risk low — category: infra proof
  Why: T-3897 shows `prove --infra` checking `docker-compose.gpu.yml` alone and failing with "has neither an image nor a build". The proof must be on what compose actually runs.
  Done when: the receipt stores the hash and text of `docker compose -f base -f override config`. A fixture override passes, and a fixture with a genuinely broken service fails.

- **Mark load-bearing hunks with a revert witness** — FEATURE — value 4 — effort L — risk med — category: evidence coverage
  Why: assumption: a green check does not show that the diff caused it. Reverting each hunk and re-running only the affected check shows which hunks the evidence actually covers.
  Done when: the receipt lists each hunk as `witnessed` (the check went red when it was reverted) or `unwitnessed`. A planted no-op hunk comes out `unwitnessed`.

- **Ship performance receipts with raw samples and a noise control** — FEATURE — value 4 — effort M — risk low — category: performance proof
  Why: the request names performance. Assumption: a single timing number is unauditable.
  Done when: the receipt holds the raw per-run samples, a no-op control run on the same box, and a 20-line stdlib script that recomputes the verdict. If the control's variance exceeds the claimed gain, the verdict reads `inconclusive`.

- **Write a data-before-and-after receipt** — FEATURE — value 4 — effort M — risk low — category: data proof
  Why: "data" is one of the requested proof domains. Assumption: migrations like the `~/.claude/foreman` to `sampo` move currently rely on the migration's own assertions.
  Done when: the receipt records row or file counts, a schema hash, and hashed samples before and after, with redaction applied. A planted dropped row turns it red.

- **Bind each doc claim to the command that proves it** — FEATURE — value 4 — effort M — risk med — category: docs vs code
  Why: the README makes concrete claims such as install steps, "stops the commands you'd never want run" and badge/test claims. Assumption: nothing re-checks them when the code changes.
  Done when: a doc sentence tagged with a proof command is run in a clean copy and the receipt stores its output. A deliberate rename in the code flips the doc claim to `drifted`.

- **Ship a flow receipt for UI changes with the user's own sentence on top** — FEATURE — value 4 — effort L — risk med — category: UI and intent
  Why: "does it do what the user meant" is the hardest case. The pack shows UI asks (live page, pane) landing without an observable check.
  Done when: the receipt opens with the quoted ask, followed by 3–5 step snapshots (accessibility-tree hash plus a screenshot link) and a replay script. A run with a changed element order fails the replay.

- **Export a receipt as one offline HTML file** — FEATURE — value 3 — effort S — risk low — category: surface
  Why: assumption: the user reviews from a phone or another machine. The existing live page needs the server to be running.
  Done when: `sampo receipt html T-xxxx` writes a self-contained file under 200 KB with no external requests. A test confirms no `http` URLs appear in it.

- **Wild: let receipts fade from green to amber as their cited files change** — FEATURE — value 3 — effort M — risk low — category: delight, staleness
  Why: wild. Each receipt cites a set of files by hash, so the Board and statusline can show how stale a "proven" claim has become instead of a permanent tick.
  Done when: editing one cited file moves that receipt to amber within one tick. Reverting the edit restores green.

- **Wild: attach receipts to merge commits as git notes** — FEATURE — value 4 — effort M — risk med — category: portability
  Why: wild. The evidence then travels with `git clone`, so a stranger or another machine can run `git log --show-notes` and see proven versus unproven, with no Sampo state folder needed.
  Done when: after `sampo ship`, `git notes show <merge>` prints the receipt summary. A fresh clone with no `.sampo` state still verifies it.

- **Wild: generate a release honesty badge from the receipts** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: wild. The README already carries a tests badge. A badge reading "claims: N proven, M unproven, K drifted" built from the receipts makes the unproven labels the selling point.
  Done when: the badge file is regenerated at ship, and a planted drifted receipt changes its numbers.

- **Wild: a daily cold spot-check of one random old receipt** — FEATURE — value 3 — effort M — risk med — category: calibration
  Why: wild. Receipts rot silently. Replaying one randomly chosen closed task's receipt each day on idle hardware measures the real replay rate.
  Done when: the scorecard shows a replay pass rate, and a seeded stale receipt is picked and flagged within a week of ticks.

Next question: Which verdict would the user rather see wrongly labelled, `proven` or `unproven`, and do the existing close gates treat the two errors differently?
Next question: What is the cheapest receipt format that other harnesses (Codex, Gemini CLI, opencode) can also write, so Sampo can audit work it did not run?
