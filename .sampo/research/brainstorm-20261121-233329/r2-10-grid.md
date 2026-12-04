# Brainstorm — lens: grid

Grid used: surfaces are Board (web), terminal `sampo`, `sampo mcp`, hooks/briefs, `sampo code` (smith), and the land train. Actors are the user, Claude, a local model, other harnesses, and an unattended run. Failure modes are missing, wrong, slow, unsafe, and unclear. Each idea names its cell.

- **Tune card descriptions against a reach set** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: cell MCP × Claude × wrong. The pack shows no real card call ever. A model picks a tool by its description, and T-1620 already tunes playbook descriptions the same way. Assumption: card.json `purpose` and `examples` are written for humans.
  Done when: for 30 recorded Claude task prompts, the right card's pick rate rises after tuning, measured offline.

- **Gate MCP card tiers by capability** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: cell MCP × Claude × unsafe. Cards read, change or create files. Exposing them needs read-only cards auto-allowed and applying cards routed through Ward and a grant. Assumption: the MCP server has no write path yet.
  Done when: an MCP `card_call` of a changing card without a grant returns a typed refusal, and a read card runs without a prompt.

- **Grammar-constrain local-model card inputs** — PERFORMANCE — value 4 — effort M — risk med — category: local models
  Why: cell smith × local × wrong. Each card already has an inputs JSON schema, and a Session allows only three failed calls. Feeding the schema to constrained decoding, if the engine supports it, removes `bad_input` outright. Assumption: the local engine accepts a grammar or JSON-schema mode.
  Done when: the bench shows zero `bad_input` results across all cards on a local model.

- **Lift tests.json into few-shot call examples** — FEATURE — value 4 — effort S — risk low — category: local models
  Why: cell smith × local × missing. Every card carries tests with real inputs. A 4B-class model has a small context. Show it a top-8 menu where each line carries one verified example call. Assumption: tests.json inputs are valid call examples.
  Done when: bench cards-on success for a small model rises versus the one-line menu, on the same scenarios.

- **Run a warm card daemon** — PERFORMANCE — value 4 — effort M — risk med — category: latency
  Why: cell terminal × Claude × slow. A card call spawns Python plus a Landlock jail, and a Read is instant. If a call is not faster than a Read, big models will never choose it. Assumption: startup dominates for reader cards.
  Done when: a warm `py-outline` call takes under 50 ms and the jail is still enforced, checked by a test.

- **Turn the repo-shape modules into cached checker cards** — PERFORMANCE — value 4 — effort M — risk low — category: land train
  Why: cell land train × unattended × slow. T-4542 notes builders re-run six repo-shape modules before their report, and the train's shape stage reruns them. As cards, they can be keyed by tree hash and run once per batch.
  Done when: a batch of 6 lanes runs each shape check once, and the train log shows the cache hits.

- **Compile every standing steer into a checker card** — FEATURE — value 4 — effort M — risk med — category: governance
  Why: cell hooks × unattended × missing. The steer rule says every steer becomes an automatic check via `fm decide --check`. Making those checks cards puts them on the same call path, ranking and ledger as everything else. Assumption: the current checks are scripts outside the card store.
  Done when: `sampo card list` shows a steer-kind card for at least 10 steers, and one red-first test fails when a diff breaks a steer.

- **Show a false-pass rate per card on the Board** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: cell Board × user × unclear. The pack's ledger ideas count calls and savings. They never count a card whose checker passed but whose lane was later sent back by review or red trunk. Assumption: audit records link a lane to the cards it called.
  Done when: the card panel lists the top 5 cards by escaped defects, each with a link to the reverted lane.

- **Verify Landlock is enforced at doctor time** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: cell terminal × unattended × unsafe. This host is a hardened kernel, and a jail that silently falls back to unconfined would defeat the "confined" promise. Assumption: the fallback path exists.
  Done when: `sampo doctor` runs a probe card that tries to open a socket and a path outside scope, and it fails loudly if either succeeds.

- **Give other harnesses a generated card menu in AGENTS.md** — FEATURE — value 3 — effort S — risk low — category: reach
  Why: cell other harnesses × agent × missing. T-0335 (MCP grants on Codex, Gemini CLI and opencode) is blocked, but a CLI-only path works anywhere. Emit the ranked menu plus the `sampo card call` syntax from `sampo map` (T-0365). Assumption: those harnesses read AGENTS.md.
  Done when: a Codex session's prompt contains the menu and a recorded call succeeds.

- **Redact secrets from card ledgers and results** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: cell terminal × local × unsafe. Once calls.jsonl exists it will hold inputs and outputs, and the card inputs can come from untrusted or private text. Assumption: no redaction exists in the ledger yet.
  Done when: a planted token in an input never appears in calls.jsonl, and a test proves it.

- **Wild: Cache answer cards for repeated questions** — FEATURE — value 4 — effort M — risk med — category: compression
  Why: wild; cell Claude × slow. Mine the questions Claude asks repeatedly ("where is X defined", "who calls Y"). Memoize each answer as a card keyed on file hashes, so the reply is instant and exact until the files change.
  Done when: a second identical question returns the cached facts with zero file reads, and an edit to a source file invalidates the answer.

- **Wild: Have a cold model adversarially fool each checker nightly** — SECURITY — value 3 — effort M — risk med — category: reliability
  Why: wild; cell card store × unattended × wrong. A different-family model, which per the steers should not be Foreman's own author, writes wrong-but-passing outputs. A checker that passes one is quarantined. This goes past admission mutation tests because the attack evolves.
  Done when: a seeded weak checker is quarantined within one nightly run.

- **Wild: Let a card publish its own break-even** — FEATURE — value 3 — effort S — risk low — category: economics
  Why: wild; cell Board × user × unclear. Each card shows authoring tokens divided by tokens saved per call, in calls to repay. Cards that will never repay are flagged, which turns "a crap ton more cards" into a budget the user can read.
  Done when: the Board lists each card's break-even, and a card with zero calls shows "never".

Cells left empty:
- Phone and notification surfaces: the pack has no evidence that cards matter there.
- Board × agent: nothing consumes the Board.
- Unclear × unattended: already covered by the earlier "explain non-applied results" idea.
- Slow × user: the live page's load time is a separate ask, not a card one.

Next question: Which of Claude's per-turn habits (Read, Grep, a `sampo` verb) are cheaper to answer by card, and what is the break-even latency?
Next question: Does the local engine here support grammar-constrained decoding, and does Landlock actually run on this hardened kernel?
