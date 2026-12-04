# Brainstorm — lens: grid

## Grid used

- **Surfaces:** terminal (`sampo` verbs), Board (live page), `sampo mcp`, hooks / session path, `sampo code` (smith).
- **Actors:** user, Claude (big model), local model, unattended run (drive, lanes).
- **Failure modes:** missing, wrong, slow, unsafe, unclear.

Earlier rounds covered most "missing" and "slow" cells for visibility and nudges. These ideas go into the cells they left thin.

- **Cells left empty:**
  - Phone × any failure: earlier rounds already cover triage there, and a card call on a phone has no distinct failure.
  - Codex/Gemini/opencode × unsafe: T-0335 and T-0336 are blocked on live verification, so any idea would be a guess.
  - User × slow: nothing in the pack shows the user waiting on a card.

## Ideas

- **Give card calls their own guard grant class** — SECURITY — value 5 — effort M — risk med — category: unattended × hooks × unsafe
  Why: T-5379's guard hard-denies ordinary commands in unattended sessions, and cards were never exercised there. Without a grant, the best card path is blocked in the drive. Assumption: the guard keys on argv words.
  Done when: an unattended-session test calls `sampo card call` and `sampo mcp` card tools without a denial, while the guard still denies a look-alike command.

- **Tag every card call with its provenance** — FIX — value 4 — effort S — risk low — category: user × Board × wrong
  Why: no `calls.jsonl` exists, and the only calls come from tests and the bench. The CPU-peak bug (438 cores) shows how a metric can read healthy while measuring the wrong thing. Tags: real, bench, test, shadow, drive.
  Done when: the Board and `sampo doctor` count only `real` and `drive` rows toward use-rate, and a bench run leaves the use-rate at 0.

- **Return token-capped result envelopes with a fetch handle** — PERFORMANCE — value 4 — effort M — risk low — category: Claude × MCP × slow
  Why: big models pay context for every card fact. T-0828 (compact output with fetch-back) is deferred, and cards are the cleanest place to try it. A result carries a summary under N tokens plus `card fetch ID` for the rest.
  Done when: a py-outline result over a large file stays under the cap and the full text is retrievable by handle.

- **Fence card output as untrusted data on the model side** — SECURITY — value 4 — effort S — risk low — category: Claude × MCP × unsafe
  Why: readers return repo text, such as docstrings and comments, straight into the model's context. T-5560 (`outside.py:46`) already shows attacker-chosen text reaching a sink. Earlier ideas hardened card inputs, not outputs.
  Done when: a card result containing "ignore previous instructions" reaches the model inside a marked data block, and a test asserts the marker.

- **Check each card's declared verbs and paths for rename drift** — FIX — value 3 — effort S — risk low — category: agent × terminal × wrong
  Why: the Foreman→Sampo rename and the rules-file move (T-5048) show names shifting under cards. `card.json` already lists files read, so it can list verbs too.
  Done when: renaming a verb a card calls turns `sampo doctor` red naming that card.

- **Render each card per model tier** — FEATURE — value 4 — effort M — risk med — category: local model × smith × unclear
  Why: a local model and Claude read the same `card.json` today. A small model needs worked examples and a shorter schema, and Claude needs only a line. The bench can pick the render per model. Assumption: the bench's cards-on arm is sensitive to wording.
  Done when: for one local model, the bench pass rate with the tier render beats the single render on the same scenarios.

- **Make agents record why they skipped an offered card** — FEATURE — value 3 — effort S — risk low — category: agent × hooks × unclear
  Why: use-rate alone won't say whether a card is bad, mis-ranked or irrelevant. A one-word decline reason (not-relevant, too-slow, distrust, unclear-inputs) fed to ranking turns each skip into a signal.
  Done when: `sampo card rank` demotes a card after three `unclear-inputs` declines and shows that reason.

- **Lease files across concurrent sessions at apply time** — SECURITY — value 3 — effort M — risk med — category: other agents × apply × unsafe
  Why: apply only checks that files are unchanged. The pack says the kith session is working at the same time, and lanes run in parallel. A lease with a short TTL would turn a late race into a typed `stale` result.
  Done when: two simultaneous calls on the same file yield one `applied` and one `stale`, with no torn write.

- **Stamp fact results with tree hash and age** — FIX — value 3 — effort S — risk low — category: Claude × readers × wrong
  Why: a reader like py-callers is correct only for the tree it read. A model that acts on it after an edit gets a confident wrong answer. A stamp makes staleness visible.
  Done when: a fact result carries `tree=<hash>` and the agent-facing text says "stale" after the files change.

- **Send a card kit to every pace-downgraded subagent** — FEATURE — value 4 — effort M — risk low — category: unattended × hooks × slow/wrong
  Why: T-5562 sends Agent launches to haiku while pace holds. A weaker model gains most from a card (the whole premise of the bench), and this is a concrete trigger that guarantees real use.
  Done when: a downgraded launch's brief names 3 ranked cards and a test shows the kit is absent on a non-downgraded launch.

- **Add "nothing to do" negative cards (wild)** — FEATURE — value 3 — effort M — risk low — category: Claude × missing
  Why: assumption: agents waste turns confirming absence, such as no callers, no stale registry entry or no change needed. A card that returns a checked "none, here is how I looked" ends the search.
  Done when: one negative card (`no-callers`) returns a result with its search scope, and a session uses it instead of three greps.

- **Run a stranger test on every card's description (wild)** — FEATURE — value 3 — effort M — risk low — category: all actors × unclear
  Why: reach-set tuning measures whether a card is found, not whether it is understood. A tool-less child sees only `card.json` and predicts the output on a sample, and a mismatch means the purpose text misleads.
  Done when: a card whose child prediction diverges from the checker-passed result is flagged and its description is rewritten by the next `card grow`.

- **Disable one card per project for a week to measure what it was worth (wild)** — FEATURE — value 3 — effort M — risk med — category: user × Board × unclear
  Why: the bench is synthetic, and the A/B-per-task idea needs volume that real use doesn't yet have. A weekly ablation gives a counterfactual from the real stream of tasks.
  Done when: the Board shows turns and fix-rounds with and without one card across the week's ablation, and a card with no gap is marked for retirement.

## Next questions

Next question: Once real calls are logged, what is the smallest call volume per card at which a use-rate or ablation result means anything?

Next question: Can an unattended run's card calls be audited after the fact by a model other than the one that made them?
