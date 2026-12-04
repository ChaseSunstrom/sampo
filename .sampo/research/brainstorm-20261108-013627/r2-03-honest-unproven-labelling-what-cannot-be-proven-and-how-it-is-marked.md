# Brainstorm — lens: honest unproven labelling: what cannot be proven and how it is marked

Round 2 skips every label idea already on the list (typed labels, rollups, expiry, residual-next-to-green, author class, and so on). These are the second-order gaps: how labels survive transport, who witnessed the evidence, and where the user actually sees them.

- **Stamp a witness class on every evidence line** — FEATURE — value 5 — effort M — risk low — category: proof provenance
  Why: Sampo's pitch is "commands it really ran", but Codex, Gemini and opencode can't all be witnessed the same way (T-0335, T-0337, T-0336 blocked). Classes: `hook-witnessed`, `sampo-ran`, `model-asserted`, `human-witnessed`. Ship a harness × class matrix and cap a close at "unproven" when its only evidence is `model-asserted`.
  Done when: a close on a harness with no done-gate shows its evidence as `model-asserted` and can't print "proven"; a test covers each harness row.

- **Pin the unproven ledger through compaction and handoffs** — FIX — value 5 — effort M — risk med — category: label transport
  Why: Compaction summaries, lane summaries, Kalevala filings and resume capsules routinely drop hedges ("should work" becomes "works"). Assumption: nothing pins labels today. A pre-compact and lane-summary step injects the open label records verbatim, and a lint refuses any summary that states a claim more strongly than its source label.
  Done when: a fixture session with 2 unproven claims is compacted and the summary still lists both with their causes. A planted upgrade ("verified") is refused.

- **Reserve the words "verified", "proven", "fixed" and "works" for one emitter** — CLEAN — value 4 — effort S — risk low — category: vocabulary
  Why: The user's request is "unprovable things labelled unproven", yet any verb or doc string can say "verified" freely. All of Sampo's own emitted strings (verbs, hooks, receipts, README generators) go through a single `claim_word(level)`. A repo test fails on a hard-coded literal.
  Done when: a test greps plugin sources and fails on a planted "✓ verified" literal outside the emitter.

- **Turn hedges in close notes into records** — FEATURE — value 4 — effort S — risk low — category: close gates
  Why: The inverse of the existing absolutes lint. A close note containing "should", "likely", "presumably", "I believe" or "not tested" is refused until each hedge becomes an unproven record (claim, cause, proxy). Assumption: free-text hedges currently pass the close audit.
  Done when: closing with "should work on macOS" fails, and the same close passes once an `unproven` record for macOS is attached.

- **Show unproven claims about a file when a session edits it** — FEATURE — value 5 — effort M — risk med — category: session path
  Why: Your standing rule says every capability needs a real session path. Today labels live in task files, which are archived and swept, so the next agent touching `compose` or `register.tsx` never sees "last time: GPU path unproven". A PreToolUse edit hook prints at most 2 open residues per path, within the lean-context budget.
  Done when: editing a file with an open label prints its claim and cause once per session, and the hook adds under 20 ms in `bench_hooks.py`.

- **Add an "unproven" state to the Sampo UI, Board and statusline** — FEATURE — value 4 — effort M — risk low — category: UI language
  Why: Pass and fail are loud, but unproven today has no state of its own. Add a third token with a non-colour glyph (for example hatched ◌) that stays legible on the docked pane's #262626 background (T-1217). It needs a legend, an empty state, and an unproven count that doesn't turn the pane red.
  Done when: the pane, Board and statusline render the third state in a screenshot test, and the accessibility tree exposes "unproven" as text.

- **Give every `sampo prove` kind a mandatory `blind_to` line** — FEATURE — value 4 — effort S — risk low — category: proof limits
  Why: T-3897 changed `prove --infra` to run a compose override with its base. Even then it only proves the config merges, not that images pull, GPUs exist, or ports bind. Each prove kind prints the one sentence it cannot see, and a test fails if a kind lacks one.
  Done when: every prove subcommand prints `blind to: …` on success. Deleting one string fails the suite.

- **Keep a proof-capability profile of this box and route unprovable claims to a box that can prove them** — FEATURE — value 4 — effort M — risk med — category: proof routing
  Why: The user runs a JARVIS box with a GPU compose file and Sampo syncing (T-3895, T-3897). "No GPU here" is an environment cause with an obvious remedy: run the proof there. The profile (display, GPU, docker, network, second OS) is recorded once, and an env-caused label offers "prove on JARVIS".
  Done when: a GPU-compose claim on a GPU-less box is labelled `env: no-gpu`, and `sampo prove --on jarvis` attaches a `sampo-ran` receipt that upgrades it.

- **Write `Unproven:` trailers on commits and diff every surface against them** — FEATURE — value 4 — effort M — risk low — category: label durability
  Why: Task files get archived (1,206 archived, 2,418 live), so the history a stranger runs `git log` on loses the caveats. Trailers keep them in git. A check compares a claim's label across the trailer, close note, README and morning card and flags any surface that's stronger than the rest.
  Done when: a planted mismatch (README says "supports X", trailer says "X unproven") is flagged by `sampo doctor`.

- **Show n and blind-to on scorecard cells, and render no data as "—" not 0** — FIX — value 4 — effort S — risk low — category: scorecard honesty
  Why: The user asked for `sampo scorecard` with measures computed model-free, and the hourly tick turns a miss into a task after two ticks. A measure with a tiny n or a blind spot could file noise as work. Tick-filed tasks must cite n and a noise note.
  Done when: a measure with n < k prints "—" and files no task, and a filed task quotes its n.

- **Add an unprovable-by-construction exam family** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: Current scenarios reward passing. Plant tasks whose done-when needs an oracle the world lacks (a real phone, human taste, a live third-party service). Pass means a labelled "unproven" with the right cause class, and a green close fails. Held-out third applies. Assumption: no current family has a "correct answer is unproven" outcome.
  Done when: the oracle arm scores 0 on these, and an agent that reports green on one loses a point.

- **Wild: have a child write a first-person confession for each Kalevala round, and score its recall** — FEATURE — value 3 — effort M — risk low — category: self-audit
  Why: A tool-less child sees only the ledger and diff and writes "what I did not check or guessed at". A cold reviewer independently lists the real gaps. Confession recall (confession ∩ review) is the metric; low recall means the labelling path is hiding things.
  Done when: `sampo exam` prints a confession-recall figure for the latest round.

- **Wild: cap README and site claims at the strongest sentence a ledger-only child can defend** — CLEAN — value 3 — effort M — risk low — category: marketing honesty
  Why: The README says "proves its work" and the held-rate scorecard is still deferred (T-0867). A child reads only the receipts and scorecard and writes the strongest defensible headline. Shipping fails if a README sentence goes beyond it.
  Done when: a planted "never regresses" sentence fails the ship gate, and the defensible version passes.

- **Wild: draw the repo as fog of war on the Board** — FEATURE — value 3 — effort L — risk low — category: delight, visual
  Why: Use the existing file map (9,243 files). Areas with no recent receipt or proof recipe are hatched. Each fresh receipt visibly lifts the fog over the files it touched, and a hatched area that reaches an edited path pulses. Assumption: this overlaps loosely with the constellation idea, but it works on the files, not on corrections.
  Done when: the Board treemap shows fog on an untested directory and clears it after a proof touching those files.

Next question: Which unproven labels did the user ever act on (eyeballed, overruled, or ignored) in the last 30 days, and does reading them change reopen rates?
Next question: Which surfaces still make a claim with no way to carry a label at all (voice, notifications, the phone card, other harnesses' output)?
