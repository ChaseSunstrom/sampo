# Brainstorm — lens: inversion

- **Expire every finding by default** — FEATURE — value 4 — effort S — risk low — category: noise
  Why: assumption: an unacted finding is a slow leak. The 325-item inbox and the 22 stale "unmerged" lanes both show backlogs outliving their premise.
  Done when: a finding unacted for N days closes as "expired: silence", and the same fingerprint re-opens only if its code region changes. A test clock proves both.

- **Cap fix-generation depth** — FIX — value 4 — effort S — risk low — category: runaway
  Why: assumption: a fix's own diff can trigger new findings, which trigger more fixes. Nothing in the pack bounds that chain.
  Done when: a finding born from an Initiative fix carries generation=n, generation 3 is filed read-only, and a planted fix-spawns-finding repo stops at depth 2.

- **Exclude scout-authored changes from its own ranking signals** — FIX — value 4 — effort S — risk low — category: feedback loop
  Why: `sampo hotfn` ranks by churn × size × FIX-task touches. Initiative's own fixes raise those touches, so it keeps ranking the spots it just fixed.
  Done when: on a fixture, a function fixed three times by Initiative has the same hotfn rank as before those commits, and the rank still moves for human fixes.

- **Go dormant when nobody is reading** — SECURITY — value 5 — effort M — risk low — category: runaway
  Why: nights run unattended, the drive keeps filing, and the user's words show repeated surprise at what piled up unseen. The existing dead-man idea covers undo, not whether anyone is reading.
  Done when: after N days with no Board view or `sampo status` call, Initiative drops to read-only (map and report, no new lanes), and the first user touch restores it. A test clock covers both transitions.

- **Reaper for Initiative's own footprint** — CLEAN — value 4 — effort M — risk med — category: resources
  Why: state is 2.4 GB, `.sampo/` holds most of the 9,243 mapped files, and 22 lanes sat "unmerged" after hand closes.
  Done when: a budget (disk, worktrees, processes, ledger MB) is enforced per repo. Over budget, Initiative reaps only its own merged or abandoned artifacts and prints what it removed and why, and a flood fixture ends under budget.

- **Keep security proofs on loopback only** — SECURITY — value 5 — effort M — risk med — category: abuse
  Why: "security holes" plus "prove each" means Initiative will write exploit repros. A repro that touches a real host would turn a scan into an attack.
  Done when: any proof run under a netns or egress deny fails on a non-loopback connect and records "proof tried to leave the box". A planted SSRF-style fixture is proved in-process.

- **Scope file for repos that aren't the user's** — SECURITY — value 4 — effort S — risk low — category: authorization
  Why: assumption: Initiative runs in any repo, including vendored trees, forks and clones of other people's code. Security testing needs clear authorization.
  Done when: where `git remote` or the author history doesn't match the user, or `.sampo/scope` is missing, Initiative produces a read-only report and no lane or fix. Declaring scope enables fixes.

- **Add `sampo scout missed <ref>`** — FEATURE — value 4 — effort M — risk low — category: recall
  Why: the user's asks show they file misses by hand, with no path back into detectors.
  Done when: given a fixed-bug commit, the verb replants the bug on the parent, reports which detector class should have caught it, and files either a detector task or a "no tool exists" gap. A fixture bug yields a correct class.

- **Spend by return: per-repo cadence from cost per accepted result** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: the task asks for no-request work, but nothing ties tokens and minutes to accepted outcomes per repo. Spend is only capped, not steered.
  Done when: `sampo scorecard` shows Initiative's spend per merged or acknowledged finding per repo. Cadence halves below a floor, and a replayed ledger shows the change.

- **Hush with a reason** — FEATURE — value 3 — effort S — risk low — category: noise
  Why: assumption: muting by hand is the user's loudest false-alarm signal, and today it carries no label.
  Done when: `sampo hush 4h "why"` pauses Initiative in that repo, and the reason is stored against the active findings as a negative label that detector precision reads.

- **wild — Plant a live canary bug before trusting a zero** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: wild. A silent-zero alarm can't tell a healthy repo from a broken toolchain, so each night a scratch worktree gets one tiny real bug, and tonight's "nothing found" counts only if the scout finds the canary there first.
  Done when: with a detector's tool uninstalled, the canary goes unfound and the report says "zero is untrusted". With the tool restored it is found and the worktree is discarded.

- **wild — Tombstone gallery that writes the repo's taste file** — FEATURE — value 3 — effort M — risk low — category: delight
  Why: wild. Every dismissed finding gets a one-line epitaph. After ~30 of them the scout writes "what this team doesn't care about" as a reviewable file that future ranking reads.
  Done when: a fixture with 30 dismissals yields a taste file whose rules each cite at least 2 tombstones, and the next scan suppresses those classes.

- **wild — Amnesia run: measure how much noise the memory hides** — PERFORMANCE — value 3 — effort S — risk low — category: noise
  Why: wild. Muting and dismissal memory can mask a detector that has gone bad. Weekly, on a clone, wipe the memory and count the re-alarms it would have raised.
  Done when: the report gives a suppression-dependence ratio per detector, and a detector above its ceiling is queued for retune. A seeded noisy detector is flagged.

Next question: What is the user's actual read rate on Initiative output, meaning how many of last week's filed items were opened at all, and does that justify the dormancy and expiry thresholds?
Next question: Which Initiative actions already leave the repo's checkout, such as pushes, issue replies and installs, and does each have its own explicit grant rather than riding on the general push grant?
