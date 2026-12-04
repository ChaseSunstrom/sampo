# Brainstorm — lens: proof beyond unit tests: UI, data, docs-vs-code, infra, performance

I read the pack through the "proof beyond unit tests" lens. Nearly every idea already listed is about what to prove or who judges it. The gap I see is the proof kinds themselves: UI, data, docs-vs-code, infra and performance each need a cheap, model-free check that can fail, plus an honest "unproven" label for what no check reaches. The pack's own evidence is in the late fixes. The live server ran stale code for hours, `prove --infra` failed on a compose override, and merged work sat unshipped. Each of those passed its unit tests.

- **Prove the live process runs the merged code** — FEATURE — value 5 — effort M — risk low — category: runtime proof
  Why: the live page server served stale code for hours (T-3659/T-3662 invisible until a hand restart); parlor's session never learned a renamed skill.
  Done when: `sampo prove --live` asks each long-lived process (page server, drive, hooks) for its loaded code hash, compares it with HEAD for the files it imports, and prints "stale since <commit>" for a seeded stale process.

- **Prove docs against code with executed snippets** — FEATURE — value 4 — effort M — risk low — category: docs proof
  Why: MASTER.md and README name verbs, flags and constants (SESSION_K 2→4, "four sessions a round") by hand; the rename left residue. Assumption: prose often has runnable fences.
  Done when: `sampo prove --docs` runs each fenced `sampo …` command with `--help` or `--dry-run`, resolves every named verb, flag and constant against the code, and fails on a planted doc naming a deleted flag.

- **Prove a UI change by diffing the accessibility tree and a frame timeline** — FEATURE — value 4 — effort L — risk med — category: UI proof
  Why: the pane background bug T-1217 (#262626 painted by Claude Code) is visible only on screen; the Board and mod have no non-unit proof.
  Done when: a headless browser dumps the Board's accessibility tree and a 10-frame timeline for a named change, `prove` fails if the stated element is missing, and the receipt labels the pixel-level look "unproven".

- **Prove data migrations against invariants written before the migration** — FEATURE — value 4 — effort M — risk med — category: data proof
  Why: the rename moved `~/.claude/foreman` to `sampo` and `update` runs migrations; the 9k-file `.sampo` state is the user's history.
  Done when: a migration declares row counts, id sets and checksums up front, `prove --data` runs it on a copy of real state and reports each invariant, and a seeded dropped task fails it.

- **Prove performance with instruction counts and a noise floor** — PERFORMANCE — value 4 — effort M — risk low — category: perf proof
  Why: `bench_hooks.py` measures wall time; the test-speed work (T-3436) shows wall time flakes under load.
  Done when: `bench` reports user-CPU and instruction counts over N runs with a confidence interval, and a claim of "faster" needs the lower bound to clear the noise floor in a planted-regression test.

- **Prove infra files as the tool actually runs them** — FIX — value 3 — effort S — risk low — category: infra proof
  Why: T-3897 — a compose override checked alone failed with "neither an image nor a build".
  Done when: `prove --infra` resolves each override with its base via `docker compose config` (or a stub), and a fixture pair passes where the lone override failed.

- **Print an unproven rollup that every close and the morning card carry** — FEATURE — value 5 — effort S — risk low — category: honest labels
  Why: the request says unprovable things must be labelled; the pack has no single surface for it.
  Done when: each closed task lists its claims as proven, proxy or unproven with the reason, and a close with an unlabelled claim is refused.

- **Verify the hooks fail open and stay fast on hostile input** — SECURITY — value 3 — effort M — risk low — category: hook proof
  Why: hooks run on every turn and the context is already 278k tokens; one slow or throwing hook costs every session.
  Done when: a fuzz run feeds 1,000 malformed payloads through each hook, and none exceeds the p99 budget or exits closed.

- **Prove "does what the user meant" with a hidden behavioural probe** — FEATURE — value 5 — effort L — risk med — category: intent proof
  Why: the user's asks are specific outcomes (a README with real screenshots, "ship after each train"). Unit tests can't tell whether the outcome happened.
  Done when: a close carries a probe written from the user's words before the work (e.g. "GitHub head equals main within one train"), and a task whose probe is unrunnable is labelled unproven.

- **Wild: replay yesterday's hand-work day against today's build** — FEATURE — value 4 — effort L — risk med — category: replay proof
  Why: assumption: the transcripts record hand closes and train triage. Replaying them in a ghost home shows whether the new build removes the hand step.
  Done when: one recorded routine replays offline and reports calls saved or the first divergence. (wild)

- **Wild: publish a "what we could not prove" page generated from the ledger** — FEATURE — value 3 — effort S — risk low — category: honest labels
  Why: assumption: a public list of unprovable claims with the residual risk builds more trust than a green badge. (wild)
  Done when: the site renders every unproven label with its reason and the date it was last re-checked.

- **Wild: a saboteur that breaks one thing per night and counts who noticed** — FEATURE — value 4 — effort M — risk med — category: detection proof
  Why: a proof kind that never fails proves nothing; the 22 stale "unmerged" lanes went unnoticed for a day.
  Done when: a throwaway copy takes one seeded fault each night (a stale server, a dropped doc flag, a slow hook), and the morning card names which proof kind caught it and which did not. (wild)

Next question: for each proof kind, what is the cheapest fault we could plant today that the current gates would let through?
Next question: which of the user's last 30 asks had no checkable outcome at all, and what should `sampo` do at capture when that happens?
