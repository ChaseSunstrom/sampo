# Brainstorm — lens: unspoken needs

- **Add a steer oracle card** — FEATURE — value 5 — effort M — risk low — category: agents/DX
  Why: dozens of standing steers say "never block on the user" and "pick the option most consistent with gen-0", yet sessions still have to re-derive them. The unspoken need is that the user stops being the tiebreaker. Assumption: steers are searchable text with dates.
  Done when: `sampo card call steer-answer q="may I push to main"` returns the 2026-10-30 push grant with its quote and the `fm ship` constraint, and a session that would have asked cites it instead.

- **Re-orient after compaction with a card** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: long sessions are summarised, and the exam plans forced-compaction faults. A big model most needs a one-call card there: the task in focus, lane state, and the steers that apply to its scope. Assumption: a SessionStart or compaction hook can inject text.
  Done when: after a forced compaction in a fixture session, the first turn contains a card result naming the open task, its lane and at least one applicable steer.

- **Pre-resolve chores at prompt time** — FEATURE — value 4 — effort M — risk med — category: reach
  Why: "exists ≠ used" holds because the model has to remember to call a card. A UserPromptSubmit hook can match the user's words to a read-only fact card and hand over the result before the model starts. Assumption: a cheap matcher against card `examples` is enough.
  Done when: the prompt "who calls resolve_scope" yields additionalContext holding py-callers output, and a ledger row marks it `prefetched`.

- **Seal the card store against hand edits** — SECURITY — value 4 — effort S — risk low — category: integrity
  Why: 36 authored cards live in state and were written by a local model. Their gen.py and check.py are executed and their bytes are applied. Assumption: nothing pins a card's hash today.
  Done when: editing an authored card's gen.py outside `sampo card grow` makes the next call return a typed `integrity` result, and `sampo doctor` names the card.

- **Keep secrets out of the scratch copy** — SECURITY — value 4 — effort S — risk low — category: confinement
  Why: a call copies the files in scope to scratch and runs a model-authored generator on them. Scope globs can sweep in `.env` or key files. Assumption: no secret-file deny-list exists on the copy path.
  Done when: a card whose scope matches `.env` and `*.pem` gets scratch without them, plus a visible `withheld` note, and the test proves the bytes never reach the jail.

- **Refuse protected-core scope at authoring time** — SECURITY — value 4 — effort S — risk low — category: authoring
  Why: `card grow` lets a local writer draft cards from card requests. A draft that declares changes under Ward-protected paths or the guard should need the user's yes, not pass on its own tests. Assumption: protected paths are enumerable.
  Done when: a drafted card declaring `plugin/hooks` as changed stays `proposed` with the reason "needs core yes" and is never admitted by passing tests alone.

- **Run card calls at idle priority** — PERFORMANCE — value 3 — effort S — risk low — category: load
  Why: the user's CPU complaints are the Board polling at 10 s load, the mod costing half a core, and the 438-core peak. A card burst while the kith session runs adds to that. Assumption: calls currently run at normal nice.
  Done when: confined card runs execute at nice 19 with an I/O idle class, and a test shows the call waits and then succeeds while a synthetic load average sits above its threshold.

- **Make reviewers cite card results** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: the user asked that a reviewer's report record its own lens audits instead of the lead typing them. Combine that with cards: the report carries card call ids, and the close checks that they exist. Assumption: ledger rows get ids.
  Done when: closing a lane whose review report names a card id absent from the ledger is refused, and a present id fills the lens-audit line automatically.

- **Ship a `/card-new` skill that authors inside the live session** — FEATURE — value 4 — effort M — risk low — category: DX
  Why: authoring routes a request to a local writer, then Sonnet. With limits lifted, the current Claude session could write gen.py, check.py and tests.json itself, then submit them to the same confined admission. Assumption: admission has an entry point for a pre-written draft.
  Done when: running the skill on one recurring chore produces a card that passes `sampo card test` and appears in `sampo card list`, without spawning a child.

- **Wild: run an overnight local shadow lane** — FEATURE — value 4 — effort L — risk med — category: unattended work
  Why: the user wants work done without prompting. For the top small inbox task, a local model plus cards only drafts the change in a throwaway lane, and the morning digest says which drafts passed their gates. Assumption: a local engine runs overnight.
  Done when: one task in a fixture repo gets a nightly draft lane, never merged, with a pass/fail line, its cost in seconds and the cards it used.

- **Wild: add `sampo card again`** — FEATURE — value 3 — effort S — risk low — category: DX
  Why: the user repeats chores such as the registry edit, the cap fix and the same lint across siblings. Replaying the last successful call on the next matching target is the smallest possible habit-to-card step. Assumption: calls are ledgered with inputs.
  Done when: after one applied call, `sampo card again` proposes the same call on the next file that matches the card's scope and runs it only after `--yes`.

- **Wild: write a handoff file of pre-filled card calls at a usage limit** — FEATURE — value 3 — effort M — risk med — category: continuity
  Why: the user said usage limits are lifted for now, which implies they return, and they hate stalls. When the pace nears the horizon, the session writes the next three card calls, inputs filled in, for the local smith to resume. Assumption: `sampo code` can read a call script.
  Done when: simulating a limit produces a handoff file, and `sampo code --resume` executes its calls and reports each typed result.

- **Wild: add a "which of my asks was a card" digest** — FEATURE — value 3 — effort M — risk low — category: attention
  Why: the user's real KPI is their own turns, and the recorded asks (T-5549 to T-5565) read like chores. Each week, replay those asks against the deck and show which ones a card would have answered, and which empty cell would. Assumption: asks are stored verbatim.
  Done when: the digest lists each recent ask with `covered by <card>` or `gap: <area>`, and each gap is filed as a card request.

Next question: Which of the user's own recurring messages are about attention (waiting, hand-running, re-explaining) and not about code, and can any card address those directly?
Next question: What is the smallest set of cards that must be called in a real, non-test session for the user to believe "actually used"?
