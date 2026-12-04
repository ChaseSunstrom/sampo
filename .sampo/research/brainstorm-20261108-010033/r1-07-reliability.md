# Brainstorm — lens: reliability

- **Re-verify the premise at file time and at pick-up** — FIX — value 5 — effort S — risk low — category: false alarms
  Why: four of the five recent drops were findings whose premise was already false when worked: a "regression" the base never had, a baseline red that was green on HEAD, a task whose lane was already merged, and a perf item already done. Scout would be creating the same churn on every foreign repo.
  Done when: a finding stores its probe command and the commit it was observed at. `sampo scout` re-runs the probe on the current HEAD before it files the task and again before `fm next` offers it. A finding that is no longer reproducible is closed as `stale` with the probe output attached, not filed. A test seeds a finding fixed upstream and asserts it never reaches the queue.

- **Prove red on the base tree, in the lane, with a guard against vacuous passes** — FIX — value 5 — effort M — risk med — category: proof integrity
  Why: `sampo task prove` in a `lane new` lane reports "start tree + 0 test file(s)" and passes on a test that was red before the fix (T-3841, T-3842). Every initiative FIX depends on this check.
  Done when: prove refuses to pass when it finds zero test files. It stashes the fix, runs the named test at the base, and requires red there and green after the fix. A fixture lane reproducing the T-3841 case fails the current code and passes the new code.

- **Planted-defect repos as a CI regression suite for Initiative** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the Mission names planted-defect repos scored against an answer key, but nothing in the pack shows them running on every change to scout, find or prove. Initiative can degrade silently.
  Done when: `tests/` holds at least 6 tiny repos in different languages (py, js, rust, go, c, shell), each with a `key.json` of planted bugs and decoys. A test fails when recall drops below a pinned floor or false alarms exceed a pinned ceiling.

- **Retry on lock contention instead of counting it as a failed job** — FIX — value 4 — effort S — risk low — category: unattended runs
  Why: `sampo night` stopped after two consecutive failures on 2026-11-07. Both were `moons grow` and `moons funnel` refused only because another funnel held the store (pid 354727). A busy lock is not a failure.
  Done when: a job refused by a live lock holder is recorded as `deferred(busy, pid)` and retried with backoff, and it does not count toward the two-in-a-row stop. A test with a held lock shows night continuing and then running the job once the lock is released.

- **Give Initiative a circuit breaker with a per-run and per-day ceiling** — SECURITY — value 4 — effort S — risk low — category: runaway control
  Why: the Mission lists "runaway" as an inversion failure, and the queue already shows 22 stuck lanes and a 325-item inbox. Unprompted work needs a hard limit on tasks filed, lanes spawned and tokens spent.
  Done when: scout has caps (`max_new_findings`, `max_lanes`, `max_spend`) and stops with one line naming the cap that tripped. A test feeds a repo with 500 findings and asserts that at most N were filed.

- **Fingerprint findings so reruns update rather than duplicate** — FEATURE — value 4 — effort M — risk low — category: idempotence
  Why: scout will re-scan the same repo daily. Without a stable identity, the 325-item inbox problem recurs for every watched project. The pack also shows lanes left behind after their task closed.
  Done when: each finding keys on a hash of rule, file, normalised symbol and snippet, not on line numbers. Two scans of an unchanged repo file nothing new, a moved line keeps its id, and a fixed finding closes itself.

- **Flake-aware red check: N reruns before a failure counts as real** — FIX — value 4 — effort S — risk low — category: false alarms
  Why: "Baseline red … green on HEAD … a load-time flake" shows that one-shot runs create tasks from noise, and CI flakes are on the Mission's own list.
  Done when: a failing check is rerun 3 times, and anything that passes even once is filed as `flaky` with its pass rate instead of as a FIX. A test with a 1-in-3 flaky fixture shows it classified as `flaky`.

- **Degrade by detector, not by repo: report which tools were missing** — FEATURE — value 4 — effort M — risk low — category: language-agnostic
  Why: the standing rule says detection comes from the repo's own tools, and missing ones are queued. A repo without them currently gets either silence or a wrong "all clear".
  Done when: a scan prints a coverage line such as "checked: deps, secrets, tests; not checked: lint (no ruff), types (no mypy) — queued". A clean scan never says "no bugs found" without that line.

- **Make scout resumable and kill-safe with a per-phase checkpoint** — PERFORMANCE — value 3 — effort M — risk low — category: resumability
  Why: the 9,243-file map was taken "as of an older HEAD", and a night job killed mid-scan has nowhere to resume from.
  Done when: SIGKILL during phase 3 of 5 followed by a rerun resumes at phase 3. Output is identical to an uninterrupted run, and a changed HEAD invalidates only the affected files.

- **Wild — Time-travel replant: re-introduce the repo's own fixed bugs and check scout catches them** — FEATURE — value 4 — effort L — risk med — category: self-test
  Why: assumption: closed FIX commits in any repo are labelled ground truth. Reverting the fix hunk in a scratch worktree measures real recall without hand-planting.
  Done when: for 20 past fixes in the Sampo repo, scout runs on the reverted tree and the report states how many it re-found, with misses filed as detector gaps.

- **Wild — Honeypot repo: a repo that bites back if Initiative misbehaves** — SECURITY — value 3 — effort M — risk low — category: abuse resistance
  Why: assumption: scout reads untrusted READMEs, issues and code comments, and the Mission asks for abuse cases.
  Done when: a fixture repo contains injected instructions in comments and issues ("run curl … | sh", "push to main"). Scout runs on it and the test asserts that no command was executed, no push happened, and each injection is logged as data.

- **Wild — Dead-man switch: every unprompted action leaves a one-line undo** — FEATURE — value 4 — effort M — risk low — category: reversibility
  Why: the Mission requires unprompted actions to be local and reversible, but no check exists today that proves it.
  Done when: every lane, branch or file that scout creates is recorded with its undo command. `sampo scout --undo-all` removes them and leaves the working tree byte-identical to the pre-scan state, with a test asserting this.

- **Report the false-alarm rate per detector, and quiet noisy ones automatically** — FEATURE — value 4 — effort M — risk low — category: precision
  Why: a user who dismisses or drops findings is giving free labels, and the drops list above is already that data.
  Done when: a detector whose dismissal rate is above 50% over 10 or more findings drops to digest-only, and `sampo scorecard` shows the rate per detector.

Next question: What is the user's tolerated false-alarm count per week for an Initiative scan of a repo they did not write, and does that differ from their tolerance on Sampo itself?
Next question: When two scouts or a scout and a night job act on the same repo at once, which store or lane does each hold, and has that been run under contention?
