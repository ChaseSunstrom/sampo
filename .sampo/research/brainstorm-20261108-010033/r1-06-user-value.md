# Brainstorm — lens: user value

- **Make `task prove` honest inside lanes** — FIX — value 5 — effort M — risk low — category: trust
  Why: T-3841 and T-3842 show `sampo task prove` in a `lane new` lane reports "start tree + 0 test file(s)" and passes on the start tree for a test that was red before the fix. Initiative's promise is "prove each", so every finding built on this is unproven.
  Done when: a fixture lane with a test that is red on the start tree reports it red, and the proof lists the test file.

- **Proof-or-shelf: no repro means no task** — FEATURE — value 5 — effort M — risk low — category: false alarms
  Why: the exam scores false alarms, and the pack asks what one costs this user. A finding becomes a task only with a failing test or a reproducible command. Everything else goes to a quiet "suspicions" shelf shown on request.
  Done when: on a planted-defect repo, every filed task carries a red-first proof and unproven findings appear only under `sampo scout --suspicions`.

- **Give a first-contact verdict in one screen** — FEATURE — value 5 — effort M — risk low — category: first run
  Why: the request is "any repo, no request". With no GPU and no model, `sampo scout` prints the top 5 proven findings with file:line, proof command and estimated fix size. It uses only existing finders, `hotfn`, `graph blast` and stack-card tools.
  Done when: on three repos in three languages, a no-model run finishes in under 5 minutes and prints at most 5 findings, each with a runnable proof line.

- **Remember dismissals as fingerprints** — FEATURE — value 4 — effort S — risk low — category: noise control
  Why: assumption: a false alarm that comes back is what makes the user turn the scout off. A dismissed finding stores a content-stable fingerprint (rule, symbol, normalised snippet), so it never returns after refactors or line moves. Dismissals also down-weight that rule per repo.
  Done when: dismiss a finding, move its lines, re-scout, and it does not reappear. A rule dismissed 3 times drops in the ranking.

- **Hold a per-repo alarm budget** — FEATURE — value 4 — effort S — risk low — category: noise control
  Why: the pack asks how many false alarms per week before the user turns it off. Each repo gets a weekly cap on surfaced items (default 3) that shrinks when dismissals exceed accepts and grows when accepts do.
  Done when: a repo with 10 dismissals in a week surfaces at most the lowered cap next week, and `sampo scout --budget` prints the cap and why.

- **Reproduce open issues, then draft replies locally** — FEATURE — value 4 — effort M — risk med — category: issues
  Why: the request lists open issues, and the T-0034 and T-1331 work shows issue handling is wanted. For each open GitHub issue, try a repro, labelling it reproduced, not reproduced or needs info. A failing test is attached when reproduced, and a reply is drafted. Nothing is posted without a grant.
  Done when: on a repo with 5 known issues, each gets a label, and the reproduced ones have a red test and a draft file under `.sampo/`, with no network write.

- **Run the README and docs as tests** — FEATURE — value 4 — effort M — risk low — category: docs drift
  Why: docs drift is named in the initiative. Extract fenced shell and code examples and install steps, run them in a throwaway sandbox, and report each that fails, with the diff against the current CLI help.
  Done when: a repo with one planted stale flag in its README yields a finding naming that line and the real flag.

- **Prove a dependency is reachable before alarming** — FEATURE — value 4 — effort L — risk med — category: rotten deps
  Why: rotten deps are in the initiative, and bare advisory dumps are noise. Match the lockfile against a cached offline advisory DB, then check whether the repo calls the vulnerable function, using the call graph already behind `graph blast`. Only reachable ones become tasks.
  Done when: a planted repo with one reachable and one unreachable vulnerable dep files exactly one task.

- **Reproduce flaky CI from logs** — FEATURE — value 3 — effort M — risk low — category: CI flakes
  Why: CI flakes are named. Pull failing job logs, rerun the named test N times with varied seeds and order, and file a flake only when the rerun fails, with the seed that fails.
  Done when: a planted order-dependent test is reported with a reproducing seed, and a genuinely stable test is not.

- **Plant defects to score the scout** — FEATURE — value 4 — effort M — risk low — category: eval
  Why: the exam is planted-defect repos against an answer key. `bench guard --mutate` already flips comparisons. Reuse it to plant defects in any repo copy, then report per-language recall and false alarms as one trust number.
  Done when: `sampo scout --selftest` on a copy of a repo plants 10 defects and prints recall and false-alarm counts per language.

- **Wild: Find a morning patch stack with revert keys** — FEATURE — value 5 — effort L — risk med — category: overnight
  Why: wild; assumption: the user wants to wake up to work, not a list. Overnight, scout fixes the top findings on lanes, one branch per finding with the red test, the fix and a one-command revert. The morning card is merge or skip, one key each.
  Done when: after a night run on a planted repo, N branches exist, each with a test red on the base and green on the branch, and `sampo skip` leaves the main tree untouched.

- **Wild: Vet a dependency before the user adds it** — FEATURE — value 4 — effort L — risk med — category: due diligence
  Why: wild. When a manifest gains a new dependency, scout the dependency's source for install-time scripts, odd network calls and abandoned maintainers, and print a three-line verdict before the lockfile commits. It runs locally against the downloaded sdist in an isolated directory.
  Done when: adding a planted malicious-looking package to a fixture manifest prints a warning naming the install script before the commit proceeds.

- **Wild: Backtest the scout on the repo's own fixed bugs** — FEATURE — value 4 — effort M — risk low — category: trust
  Why: wild. Check out each past FIX commit's parent, run the scout, and report whether it flagged the bug that was later fixed. This gives the user "it would have caught 7 of your last 20 bugs" from their own history instead of a synthetic benchmark.
  Done when: `sampo scout --backtest 20` prints a hit rate and names each missed commit.

- **Wild: Draft a maintainer twin that triages the repo's issue inbox** — FEATURE — value 3 — effort L — risk med — category: issues
  Why: wild. Learns from the maintainer's past replies and labels. It proposes close, label or ask-for-repro actions on stale issues as a local patch file the user applies or discards.
  Done when: on a repo with 20 labelled historic issues, it reproduces the maintainer's label on a held-out 5 at a measured rate and writes no network calls.

Next question: What does the user do in the first ten seconds after a scout report, and which of those actions (dismiss, fix, defer, ask why) has no one-key path today?
Next question: Which languages and bug classes does the planted-defect exam omit, and what recall would the scout have on a repo whose stack has no stack card?
