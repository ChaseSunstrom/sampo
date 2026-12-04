# Brainstorm — lens: reliability

- **Write a failure-policy matrix for every Initiative step** — FIX — value 5 — effort M — risk low — category: resilience
  Why: `sampo night` stopped after two failed jobs that were only lock refusals (pid 354727), and `task prove` passed on the start tree. Each step treats failure ad hoc. A table of step × typed cause (env, lock, tool-missing, premise-gone, real fail) → retry / skip / hold / ask would make the policy explicit.
  Done when: a test enumerates every step × cause cell, and a cell with no declared policy fails the build.

- **Enumerate crash points and kill the scout at each one** — FEATURE — value 5 — effort M — risk low — category: crash safety
  Why: the pack asks for "kill-safe" scouting, but no idea tests it systematically. Instrument every durable write (findings, task filing, lane create, ledger append), kill -9 at each, and assert recovery without a duplicate or orphan.
  Done when: a harness kills at N≥20 labelled write points and every restart converges to the same findings and task set as an unkilled run.

- **Revalidate a proof when its base moves** — FIX — value 4 — effort S — risk low — category: proof integrity
  Why: proofs run against the start tree, but the merge train advances main for hours. A stale green or red proof lands unverified. Stamp each proof with a base SHA and the hashes of its dependency blobs, and re-prove when they change before landing.
  Done when: a test advances main with a change that breaks the proof's premise, and landing refuses until the proof is re-run.

- **Make task filing file-or-attach under concurrency** — FIX — value 4 — effort S — risk med — category: concurrency
  Why: assumption: two scouts, or a scout and the night drive, can find the same defect at once. Duplicates and the 325-item inbox show filing is not atomic. Fingerprinting is already listed, but atomic file-or-attach with a lease is not.
  Done when: 8 parallel scouts on a planted repo produce exactly one task per defect.

- **Run a version-skew matrix on scout state** — FIX — value 4 — effort M — risk med — category: compatibility
  Why: a running session never learned a renamed skill, and sampo-live served stale code for hours. A worker running older code can silently misread findings written by newer code. Stamp a schema version on every record and test old-reads-new and new-reads-old, so an unknown field is preserved and a too-new record is refused loudly.
  Done when: a fixture store written by version N+1 is read by version N with zero data loss and a named warning.

- **Check checksummed state and rebuild it from the ledger** — SECURITY — value 3 — effort M — risk low — category: integrity
  Why: with 2.4 GB of state and lanes, hand closes and crashes, a torn or hand-edited findings file is plausible. Give each record a checksum, and on mismatch quarantine it and rebuild from the append-only ledger instead of crashing.
  Done when: flipping one byte in a findings file gives a named repair, with no crash and no lost finding.

- **Quarantine a finding that crashes the pipeline** — FEATURE — value 4 — effort S — risk low — category: poison pill
  Why: a finding whose fixer or prover repeatedly kills the worker should not retry forever. This is assumption-based, but it follows from "runaway" in the Mission's inversion lens. After 2 crashes, park it with the crash signature and a wake condition.
  Done when: a planted finding that always segfaults the prover is parked after 2 tries and the rest of the night proceeds.

- **Keep the cadence correct across suspend, resume and clock jumps** — FIX — value 3 — effort S — risk low — category: scheduling
  Why: the hourly tick and the "two ticks past its bar" rule use wall time. After a suspend or a DST jump, a laptop could fire a burst or skip a window. Use monotonic time plus a skip detector that coalesces missed ticks into one.
  Done when: a test with a fake clock jumped +6h yields exactly one catch-up tick, not six.

- **Conform to repo shape before scanning** — FEATURE — value 4 — effort M — risk low — category: robustness
  Why: the Mission says "any repo, language-agnostic". Shallow clones, linked worktrees, detached HEAD, no commits, sparse checkouts, LFS pointers, CRLF and submodules each break git-based assumptions (blame, bisect, churn). Detect the shape, record which finders it disables, and say so in the coverage receipt.
  Done when: a fixture per shape yields either a correct scan or a named degradation line, never a traceback.

- **Wild: write an N-version prover** — SECURITY — value 4 — effort M — risk low — category: verification
  Why: assumption: one prover bug turns every verdict into false confidence, and `task prove` already failed vacuously once. Write a tiny second verifier in a different language (POSIX shell or Go) that only checks "red on base, green on fix". Disagreement blocks the finding.
  Done when: a seeded bug in the main prover is caught by disagreement on at least one planted case.

- **Wild: run the scout through a metamorphic repo transform** — FEATURE — value 4 — effort M — risk low — category: testing
  Why: scouting should not depend on names or file order. Rename identifiers, reorder files and rewrap lines, then require the findings to map one-to-one. Divergence exposes order-dependent or name-dependent finders.
  Done when: the transformed planted repo yields the same defect set, and a deliberately name-sensitive finder fails the check.

- **Wild: run a simulated-month soak in an hour** — PERFORMANCE — value 3 — effort L — risk low — category: soak
  Why: a real soak takes real days. Drive scout, fixer and dedupe against a synthetic commit stream with an injected clock, and watch store growth, cadence drift and noise creep over 30 simulated days.
  Done when: the run prints per-day growth curves and fails if the findings store or fd count grows without bound.

- **Wild: hold a gremlin game day** — SECURITY — value 3 — effort M — risk med — category: chaos
  Why: a scheduled gremlin on a scratch repo fills the disk, revokes the lock file, truncates the ledger and removes a tool mid-run. A useful scout must report a typed degraded state and recover afterwards.
  Done when: each gremlin has a named expected outcome, and the run passes with zero silent zeros.

Next question: which Initiative failure has already happened in the user's real runs and has no regression fixture? Answering it needs the incident ledger, not the brainstorm lists.
Next question: what is the maximum tolerated time between an unattended scout failing and the user finding out, and which surface carries that signal?
