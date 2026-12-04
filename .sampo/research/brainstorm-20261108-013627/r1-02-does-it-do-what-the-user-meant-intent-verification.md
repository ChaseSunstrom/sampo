# Brainstorm — lens: does it do what the user meant (intent verification)

Earlier-question answer: the evidence in the pack (stale sessions, the live page, hand closes) suggests the user looks at the running Claude Code pane and the live page, not receipts. So intent proof should be run and shown there.

- **Run the user's sentence through their own door** — FEATURE — value 5 — effort M — risk low — category: acceptance
  Why: parlor's session never saw a landed skill, and the live page served stale code for hours. Both passed repo-side checks while the user's copy was wrong.
  Done when: closing a user-visible task runs its acceptance via the installed plugin and a fresh session's own tool listing, not the checkout. A fixture where the repo is right but the installed copy is stale makes the close fail.

- **Keep a literal-token ledger for every ask** — FEATURE — value 5 — effort M — risk low — category: intent coverage
  Why: asks carry exact tokens ("docker-compose.gpu.yml beside docker-compose.yml", "two are labelled 6", "13:16 to 23:5x", "22 unmerged lanes", "2 → 4"). Nothing checks that each was exercised.
  Done when: a model-free extractor lists the filenames, numbers, flags and verbs in the ask. The close shows each mapped to a check that touched it or marked "not exercised". A fixture ask with an unexercised token is refused.

- **Rebuild the reported symptom before fixing it** — FEATURE — value 5 — effort M — risk med — category: repro
  Why: "22 'unmerged' lanes … refused every builder" and "no code 13:16 to 23:5x" are state-shaped reports. The first proof should be that state reproduced red.
  Done when: for an ask quoting counts or times, the task builds a fixture in that shape (22 lanes, mostly merged-open) and shows it red on the start tree and green after.

- **Prove zero-config for "automatic" asks** — FEATURE — value 4 — effort S — risk low — category: defaults
  Why: T-3874 says "on by default", "unasked" and "one switch turns it off". A flag-passing test would pass while the default is off.
  Done when: asks containing automatic, by default or unasked run from an empty home with no flags. The behaviour is triggered by its real trigger (SessionStart or the idle tick), and the off switch is shown to stop it.

- **Label which of the five hops drifted on every correction** — FEATURE — value 4 — effort M — risk low — category: learning
  Why: "What earlier brainstorms missed" lists eight asks the user had to make. Nothing records whether words→need→plan→diff→behaviour lost the meaning.
  Done when: each correction gets a one-line hop label in a ledger, and `sampo scorecard` prints the count per hop.

- **Probe the live session's own view** — FEATURE — value 4 — effort M — risk med — category: remote parity
  Why: the JARVIS-box sync (T-3895) and the renamed-skill case both fail where files are right but the running session isn't.
  Done when: a verb asks the target Claude session which skills, verbs and plugin names it lists. It diffs that against disk and reports "synced on disk, stale in session" after a deliberate skew.

- **Doctest the docs against the code** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: the request names "docs against code", and the README and MASTER.md carry verb examples and counts.
  Done when: each fenced command in MASTER.md and the README runs in a fixture home with its shown output diffed. A planted stale flag fails the run, and an unrunnable block is labelled "unproven".

- **Log verifier appeals as fixtures** — FIX — value 4 — effort S — risk low — category: prover trust
  Why: `sampo prove --infra` called a compose override invalid when it was fine alone-vs-base. That is a false verdict from the prover itself.
  Done when: `sampo prove --appeal` stores (tool, input, correct verdict) as a permanent fixture. The suite replays all of them, and one added with a wrong verdict fails the build.

- **Seal a "would reject" list before building** — FEATURE — value 3 — effort S — risk low — category: negative intent
  Why: asks like "drop the Foreman name" or "lean context" have a clear wrong-but-passing shape (shims left behind, a hook that adds tokens).
  Done when: the plan carries up to three outputs the user would reject, sealed before the edit. The close greps the real run for any of them, and a fixture with one present is refused.

- **Wild: round-trip the ask** — FEATURE — value 4 — effort M — risk low — category: intent check
  Why: assumption: if a cold child, shown only the finished behaviour's transcript, reconstructs something different from the user's words, meaning was lost.
  Done when: the close stores the reconstructed ask beside the real one with a similarity verdict. A seeded task whose behaviour overshoots the ask is flagged.

- **Wild: meant-it twin** — FEATURE — value 4 — effort L — risk med — category: simulated user
  Why: the pack holds 40+ dated corrections and steers. A twin prompted only with them can try a feature cold and say "not what I meant".
  Done when: on replayed past tasks the twin rejects at least the closed ones the user later corrected. It is held out and used only as an advisory line, never a gate.

- **Wild: diff proof against first real use** — FEATURE — value 4 — effort M — risk low — category: usage truth
  Why: the user's follow-up asks show features working in tests and failing in use (the live server, a skill not loaded).
  Done when: for 14 days after a close, the first real invocation (verb or hook) is logged against the acceptance run. A divergence (a different flag or path, or an error) reopens the task with both transcripts.

- **Name the unprovable residue by cause, per ask** — FEATURE — value 3 — effort S — risk low — category: honesty
  Why: the request says to label unprovable things unproven. A flat "unproven" doesn't tell the user what to look at.
  Done when: each unproven label carries one cause (needs a human eye, needs time, needs the remote box, or needs real traffic) and a 60-second user check. A close with an unlabelled gap is refused.

Next question: which of the user's past corrections were caught by a check Sampo already had, and which only by the user noticing, and what separates them?
Next question: do asks differ in how literally the user wants them taken, and can a conservative-vs-liberal reading be inferred from their history before the plan is made?
