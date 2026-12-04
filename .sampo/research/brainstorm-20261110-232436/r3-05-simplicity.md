# Brainstorm — lens: simplicity

Sampo’s heaviest cost is its own complexity: 2836 research files, 2400+ task files, 25 deferred features, dozens of hooks, and a 9-panel Board — while the user’s core complaint is “I shouldn’t need to say this.” The biggest gains come from deleting, collapsing, and making the system legible, not adding.

- **Cut the Board from 9 panels to 3: running / next / wrong** — CLEAN — 5 — M — low — ui
  Why: the user checks state constantly; a wall of panels is where “exists but not effective” hides. The three states map to the user’s actual questions.
  Done when: `sampo watch --web` renders exactly 3 panels on a fresh session, no config flag, and the Board test asserts the count.

- **One loop verb: `sampo next` owns start, verify, land, and report** — CLEAN — 5 — M — med — cli
  Why: today work is scattered across `drive`, `ship`, `focus`, `exam`, `task`. The user’s “idle until told continue” bug comes from not knowing what single action advances the whole system.
  Done when: a session can finish a task with zero verbs other than `sampo next` and `sampo ship`.

- **Collapse the steer hooks into one file, one classifier** — CLEAN — 4 — M — med — agent
  Why: mid-turn misses (T-4161) and double-counting live in a hook chain; one file is easier to test with boundary inputs (queued_command, empty, secret substring).
  Done when: one `steers.yaml`-style file plus a single classifier handles all steer detection, with a test per boundary input.

- **Delete every check that only prints a line** — CLEAN — 5 — S — low — self-check
  Why: the session notes say explicitly: “detectors that only print changed nothing.” Each print-only detector is dead weight the user must trust blindly.
  Done when: `sampo doctor` reports zero print-only checks; every remaining check blocks or files a task.

- **Merge the 2836 research files into a 3-page digest, keep raw in archive** — CLEAN — 4 — M — low — docs
  Why: 2836 files is where “exists” outruns “effective”; nobody reads 2836 files. A digest keeps the signal, the archive keeps the provenance.
  Done when: `.sampo/research/` holds a `digest.md` ≤3 pages and a `raw/` dir; the digest regenerates from raw on demand.

- **One error message, one line, no guard stack** — CLEAN — 4 — S — low — cli
  Why: “one error message, not a stack of guards” is the user’s repeated friction; a multi-line guard cascade forces the user to parse Sampo’s internals.
  Done when: every CLI error is exactly one line naming the fix or the blocker, tested with a `wc -l` assertion.

- **Make “I don’t know” a first-class, cheap state** — FEATURE — 5 — S — low — agent
  Why: the user’s root cause is reporting without looking. Letting the agent say “I can’t verify this” (one cheap probe) is simpler and cheaper than fabricating a confident claim.
  Done when: a task can close with `status: unverified` and a named probe that would flip it, with no frontier-model turn spent.

- **Collapse the 13-capability grid to 3 load-bearing ones, retire the rest** — CLEAN — 4 — M — med — coverage
  Why: a 13-row × N-surface grid is a coverage theater; the user wants outcomes, not cells. Three (find, build, prove) cover the value loop.
  Done when: `coverage.md` is 3 rows and `fm genesis check` validates against 3, not 13.

- **A “why did you do that?” one-liner on every autonomous act** — FEATURE — 4 — S — low — trust
  Why: the user’s “trust” gap is solved by legibility, not by a trust dial or dial-to-turn. One plain sentence per act is the simplest possible receipt.
  Done when: every autonomous lane start/stop/ship emits one human sentence; the Board shows it on the act.

- **Do less: the README is one screen, not a museum** — CLEAN — 3 — S — low — docs
  Why: the current README is a landing page for a product that mostly does its own work; the user rarely reads it. One screen: what it does, install, one example.
  Done when: README is ≤1 screen with no feature list; details move to `MASTER.md`.

- **wild — “Sampo is just a git hook and a file”** — CLEAN — 5 — L — high — architecture
  Why: the simplest thing that could work is a single hook that runs `sampo next` on idle, reading one state file. Everything else is a module. This is the most radical deletion available.
  Done when: a fresh install needs only one hook and one file to run the full loop; modules are optional accelerators.

- **wild — “The user never types a verb again”** — FEATURE — 5 — L — high — ui
  Why: the endpoint of simplicity is that the user only reacts; Sampo watches, acts, and explains. Every verb the user types is a failure.
  Done when: a full session ends with zero typed verbs; the user only reads and, rarely, answers a yes/no.

- **wild — “Sampo explains itself in one sentence when it errors”** — FEATURE — 4 — S — low — cli
  Why: the simplest possible error UX is one sentence: what happened, what it will do next. No stack, no guard, no code.
  Done when: every error path emits exactly one sentence; a test asserts no error exceeds one line.

- **wild — “Sampo forgets on purpose”** — CLEAN — 4 — M — med — memory
  Why: the opposite of “exists but not effective” is a memory that decays. Keeping 2400 task files forever is the anti-simplicity. Forget what the user no longer needs.
  Done when: tasks older than N days with no open dependency are moved to `archive/` and removed from active queries automatically.

- **One self-question, not a preflight chain** — CLEAN — 4 — S — low — agent
  Why: a “think before acting” preflight is already proposed as a chain; the simplest version is one question — “can I verify this against the real thing?” — answered by one probe.
  Done when: the pre-act check is one question + one probe, never more than one local-model turn.

Next question: What is the smallest set of files (and verbs) a user must touch to go from install to a finished, verified task — and which of today’s 25 deferred features would you cut first to get there?
Next question: If the Board, the README, and the 13-capability grid each lost 80% of their content, which one would the user miss first, and does that tell us which “simplicity” is the one that matters?
