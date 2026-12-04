# Brainstorm — lens: reliability

- **Normalise every detector's result into ok / found / tool-error / not-applicable** — FIX — value 5 — effort M — risk low — category: correctness
  Why: assumption: adapters read a linter's exit code and stdout, so a crash (exit 2, empty output) can read as "clean" or as findings. T-3841/3842 show a proof that falsely passed, which is the same class of silent wrongness.
  Done when: a stub detector that exits 2 with a stack trace is recorded as tool-error, never files a finding, and shows in the run summary.

- **Cage each detector with wall, CPU and memory caps and a process-group kill** — SECURITY — value 5 — effort M — risk low — category: containment
  Why: scout runs the repo's own tests and tools. Evidence: the "load-time flake" drop and the CPU-contention work, and a lane lock held by a stray pid (354727) stalled `night`.
  Done when: a fixture repo whose test forks a sleeper and spins is killed at the cap, no orphan survives, and the run records "detector X killed at cap".

- **Raise a silent-zero alarm that tells healthy-zero from broken-zero** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: Kalevala already treats "a session that files nothing failed". Scout on a churning repo can find nothing for weeks and look fine.
  Done when: after K zero-finding runs on a repo with commits, a planted-defect canary runs, and a canary miss files a FIX against scout.

- **Pin each scout run to a content-hashed snapshot of its own code** — FIX — value 4 — effort M — risk low — category: version skew
  Why: the live server served stale code for hours, and a running session never learned a skill that landed mid-session. A scan that spans a merge to scout itself mixes versions.
  Done when: every finding records the scout code hash, and a merge to scout mid-run leaves that run's results stamped with the old hash and queued for re-check.

- **Put scout-originated merges on probation with revert attribution** — FEATURE — value 5 — effort M — risk med — category: safe autonomy
  Why: assumption: unprompted fixes are the riskiest merges, and a bad one is blamed on whoever touches the code next. `sampo bisect --hunks` already exists to build on.
  Done when: a red check within N runs after a scout merge triggers bisect, and if the bisect names that commit, a revert task is filed carrying the evidence.

- **Build a hostile-repo zoo as a robustness fixture** — FIX — value 4 — effort M — risk low — category: test fixtures
  Why: initiative is language-agnostic and runs in any repo. Assumption: shallow clones, detached HEAD, submodules, LFS pointers, symlink loops, non-UTF8 names, CRLF-only files and 2 GB blobs are untested.
  Done when: scout completes on each zoo repo within its cap with no traceback, and reports what it skipped and why.

- **Give locks a lease and heartbeat, and add `sampo locks` to list holders** — FIX — value 4 — effort S — risk low — category: concurrency
  Why: on 2026-11-07 two night jobs failed only because a funnel held the moons store, and the circuit breaker then stopped the night. Extends the existing "don't count lock contention as a strike" idea with ownership and expiry.
  Done when: killing a lock holder frees the lock within one lease period, and `sampo locks` names the holder's pid, task and age.

- **Run proofs in a hermetic environment with pinned TZ, locale, seed and no network** — FIX — value 4 — effort M — risk low — category: proof validity
  Why: a "red before, green after" proof that depends on the day, the locale or the network is a flake dressed as a bug.
  Done when: a proof is accepted only if the same result comes out under two different ambient environments, and the pinned environment hash is stored with the proof.

- **Invalidate findings by the blobs they depend on** — PERFORMANCE — value 3 — effort M — risk low — category: staleness
  Why: the existing idea re-checks the premise at pickup. Tracking a dependency set (file blob hashes plus config) re-checks only affected findings across 9k-file repos.
  Done when: editing an unrelated file leaves a finding untouched, and editing a file in its dependency set marks it stale.

- **Add format canaries per adapter and per tool version** — FIX — value 4 — effort S — risk low — category: parser drift
  Why: assumption: a tool upgrade that changes its output format makes the parser silently return zero findings.
  Done when: each adapter ships a golden-output fixture, and a tool version change reruns it and flags the adapter as unverified until it passes.

- **Detect test order dependence by shuffled and parallel reruns** — FEATURE — value 3 — effort M — risk low — category: CI flakes
  Why: the flake-aware red check retries the same order. Hidden coupling needs reordering to show.
  Done when: a planted order-dependent test pair is reported as order-coupled with the minimal failing sequence.

- **Soak the drive for hours and track RSS, fds and ledger growth per tick** — PERFORMANCE — value 3 — effort M — risk low — category: long-run health
  Why: long unattended runs already stalled on a stale service. Assumption: slow leaks are unmeasured.
  Done when: a 4-hour soak on a scratch repo shows growth under a stated bound per tick, and the run fails if it leaks.

- **Find date bombs by running tests under shifted clocks (wild)** — FEATURE — value 4 — effort M — risk low — category: time bugs
  Why: wild: expiring certs, leap days, DST and year-rollover bugs are classic outages that no ordinary test run reveals.
  Done when: a planted test that fails only after 2028-02-29 is found under a faked clock and filed with that date as the repro.

- **Mutation-test scout's own detectors (wild)** — CLEAN — value 4 — effort M — risk low — category: self-verification
  Why: wild: `bench guard --mutate` exists. Pointing it at each finder shows which detectors no planted-defect case would notice breaking.
  Done when: surviving mutants are listed per detector, and each survivor becomes a missing-exam task.

- **Re-derive the top three findings independently as a stranger (wild)** — FEATURE — value 3 — effort L — risk med — category: proof cross-check
  Why: wild: a second tool-less pass sees only the repo and the finding title, and must reach the same proof. Disagreement lowers confidence before the user sees anything.
  Done when: for a planted defect both passes agree, and for a decoy that looks buggy but isn't they disagree and the finding is held back.

Next question: Which scout failure would the user only discover days later, and what would show it on the morning card?
Next question: Does anything stop scout's own detector code from being the thing that breaks a user's repo, such as a hook or a build step it triggers by running tools?
