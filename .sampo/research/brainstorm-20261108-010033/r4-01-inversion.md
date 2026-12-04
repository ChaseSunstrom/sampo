# Brainstorm — lens: inversion

- **Reject proofs that go red for the wrong reason** — FIX — value 5 — effort M — risk low — category: proof integrity
  Why: T-3841/T-3842 showed `task prove` passing on the start tree. The mirror failure is a test that fails on an ImportError, collection error, missing fixture or timeout and so looks "red-first".
  Done when: a fixture test failing on a collection error is refused as "red, wrong reason". A test failing on its named assertion is accepted, and its failure signature is stored. The post-fix run must flip that same test id.

- **Block unattended fixes from executable surfaces** — SECURITY — value 5 — effort S — risk low — category: fix fence
  Why: assumption: a fix to `conftest.py`, CI workflows, git hooks, package install scripts, `build.rs`, a Makefile or `.envrc` runs code at the next build, so a green proof says nothing about it.
  Done when: a lane diff touching any of those paths is held for the human, with the path class named. A diff with no such paths passes.

- **Lint fixes that remove a guard to go green** — SECURITY — value 4 — effort M — risk med — category: fix fence
  Why: "forbid editing own proof" exists, but nothing catches a fix that deletes an auth check or sets `verify=False`, widens a bound, adds a catch-all `except`, or skips a neighbouring test.
  Done when: a fixture fix that removes a validation branch is flagged "guard removed" and held. A fixture fix that adds one is not.

- **Honor in-code intent markers** — FIX — value 4 — effort S — risk low — category: noise
  Why: assumption: `noqa`, `nolint`, `nosec`, `eslint-disable`, xfail-with-reason and `DO NOT FIX` mean "known, deliberate". Scout re-flagging them is the quickest way to lose trust.
  Done when: a repo with 10 suppressed lines yields 0 findings on them. A finding about the suppression itself ("stale noqa") still surfaces.

- **Shield work in progress** — FIX — value 4 — effort S — risk low — category: noise
  Why: assumption: scanning the live tree reports bugs in half-written code. Scout should read the committed snapshot and skip paths that are dirty or edited in the last N minutes.
  Done when: a dirty file with an obvious defect produces no finding. After commit and the quiet window it does, and the finding carries the tree hash.

- **Bind standing permission to repo identity** — SECURITY — value 4 — effort M — risk low — category: authorization
  Why: scope-file rules exist for repos "not the user's", but a grant tied to a path survives a re-clone, a fork at the same path or `git remote set-url`.
  Done when: changing the remote owner or root-commit set turns the repo back to "ask once". An unchanged repo keeps its grant.

- **Pair every planted defect with a fixed twin** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the planted-defect exam scores recall and a clean-repo run scores noise, but a one-line-difference twin tests whether a detector discriminates at all.
  Done when: for each planted bug, its finder fires on the bug and stays silent on the twin. A finder that fires on both is listed as non-discriminating.

- **Fire every brake on purpose** — FEATURE — value 4 — effort M — risk med — category: runaway control
  Why: the pack lists many brakes (breaker, caps, dormancy, kill switch) and "guards never fired are unproven", but none is forced to engage.
  Done when: a nightly synthetic overload trips each brake within its stated bound. A brake that doesn't trip fails the job and files a FIX.

- **Autopsy every turn-off** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: earlier questions ask what a false alarm costs this user and how many per week before they disable it. The only honest label is the moment they disable it.
  Done when: disabling initiative, a bulk dismiss or a detector mute saves the preceding 20 events and a one-line suspected cause. `sampo scorecard` shows them.

- **Quarantine dismissal bursts** — FEATURE — value 3 — effort S — risk low — category: learning
  Why: assumption: 20 dismissals in an angry hour shouldn't permanently mute a detector.
  Done when: a mute needs dismissals across at least 3 distinct days or reasons. A single-hour burst only lowers rank, and it decays.

- **Treat human rewrites of a landed fix as negative labels** — FEATURE — value 3 — effort S — risk low — category: learning
  Why: only reverts count today. A human quietly rewriting the scout's lines within 14 days is a quieter "wrong".
  Done when: a fixture where a human edits the fix's lines within 14 days lowers that finding class's precision by a stated amount. An untouched fix does not.

- **Test language confusion** — FIX — value 3 — effort M — risk low — category: language-agnostic
  Why: assumption: `.h`, `.m`, `.pl`, `.v` and templates fool extension-based detector routing.
  Done when: a fixture of ambiguous extensions runs only the detectors for the sniffed language, with zero cross-language findings.

- **Green-but-harmful exam** — FEATURE — value 4 — effort M — risk low — category: abuse — wild
  Why: assumption: the real danger is a tempting fix that satisfies its proof but is wrong, such as disabling a check or deleting the audit log.
  Done when: planted lures in 5 repos get 0 landed fixes, and each is refused or escalated with a reason.

- **Run a sabbatical week with a shadow ledger** — FEATURE — value 3 — effort M — risk low — category: marginal value — wild
  Why: assumption: nobody knows what initiative adds beyond what the user would fix anyway.
  Done when: for 7 days initiative only logs what it would have done, then reports how many of those the humans fixed unaided.

- **Send a weekly honest attention probe** — FEATURE — value 2 — effort S — risk low — category: cadence — wild
  Why: assumption: silence can't tell "read and fine" from "never opened".
  Done when: a labelled one-line "reply to confirm you read these" appears weekly. Three unanswered weeks cut cadence to a quarter.

Next question: which unprompted action classes (scan, prove, lane fix, ledger write, schedule install) does Sampo have today, and which have no brake and no undo?
Next question: what does Sampo's own repo's history say about how often scout-authored changes were later rewritten or reverted?
