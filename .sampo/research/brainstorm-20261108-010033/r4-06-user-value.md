# Brainstorm — lens: user value

- **Close issues already fixed by HEAD** — FEATURE — value 4 — effort M — risk low — category: issues
  Why: the request lists "open issues", and the pack shows reproduction ideas but not clearing the graveyard. Many old issues are fixed by accident. Replay each issue's repro on HEAD; where it passes, draft a close-as-fixed comment that cites the commit that fixed it (found by bisect). Assumption: the repo has a GitHub issue source.
  Done when: on a repo with 5 seeded stale issues (3 fixed, 2 still reproducing), scout names exactly the 3 fixed ones with their fixing commits and drafts nothing for the other 2.

- **Prune unused dependencies, proven by a clean build** — FIX — value 4 — effort M — risk med — category: deps
  Why: "rotten deps" in the request. Existing ideas cover outdated, reachable-vulnerable and dead code, but not removal. Remove one declared dependency at a time in a lane and run the repo's own build and tests. Keep each removal that stays green as a one-line patch, and record the evidence.
  Done when: a fixture repo with 2 unused and 1 used dependency yields patches for exactly the 2 unused ones, and the used one is left alone with its failure output recorded.

- **Write the changelog line for each proven fix** — FEATURE — value 3 — effort S — risk low — category: close-out
  Why: assumption: the user ships from the repo and otherwise writes release notes by hand. The line matches the style of the last 10 entries in CHANGELOG, the release-notes file or merged PR titles. It appears in the fix's close receipt and is never applied silently.
  Done when: after a proven fix in a repo with a CHANGELOG, the receipt includes a line that parses into that file's existing format and cites the task id.

- **Forecast merge conflicts and pre-resolve them in a lane** — FEATURE — value 4 — effort M — risk low — category: git hygiene
  Why: the pack shows merge-train triage done by hand on 2026-11-08, which means conflicts are the user's recurring manual cost. Dry-merge each open branch against main (and against the user's other branches) nightly. Report the ones that will conflict and prepare a resolved merge commit in a lane, leaving the user's branches untouched.
  Done when: with two branches editing the same function, the morning report names the pair, and a lane holds a resolved merge whose tests pass while both source branches are byte-identical to before.

- **Recover abandoned work from stashes, WIP branches and dangling commits** — FEATURE — value 3 — effort M — risk low — category: recovery
  Why: assumption: unprompted scouting should also find what the user already wrote and forgot. Rank stashes and unmerged branches by recency and size. Replay each against current main (apply, then run the touched tests) and report which still apply cleanly and which would now fail.
  Done when: on a repo with 3 old stashes (1 applies and passes, 1 conflicts, 1 breaks a test), the report classifies each correctly and no stash is dropped or applied to the checkout.

- **Prove the proof: re-run every task prove on the base tree** — FIX — value 5 — effort S — risk low — category: trust
  Why: pack evidence: `sampo task prove` in a lane reported "start tree + 0 test file(s)" and passed on the start tree for a test that had been red (T-3841, T-3842). That is the most damaging failure for an initiative that sells proof. Add an independent second check at close: copy the base tree to a scratch directory, run the claimed test, and refuse a close where it does not fail there.
  Done when: a task whose test passes on the base tree is refused at close with the output shown, and a genuinely red-first task closes normally.

- **Mine the test suite's cost: the slowest 1% and the CI-minute bill** — PERFORMANCE — value 3 — effort M — risk low — category: speed
  Why: "slow paths" in the request, and the pack's CPU concerns (suite gating, hooks p95). Time every test and CI job from the repo's own logs, then propose speedups (cache, split, drop a duplicate matrix cell). Each proposal is measured before and after in a lane.
  Done when: scout reports the top 5 slowest tests or jobs with their share of total time, and at least one patch shows a measured reduction with the suite still green.

- **Show a "what changed under you" digest of upstream commits** — FEATURE — value 3 — effort S — risk low — category: awareness
  Why: assumption: the user works alongside other contributors and agents (many lanes). Summarise commits since the user last touched each area, limited to files in their open branches and tasks.
  Done when: after seeding 4 upstream commits (2 touching the user's open files), the digest lists exactly those 2 with a one-line plain summary each.

- **Open "good first issue" tickets from proven findings (wild)** — FEATURE — value 3 — effort M — risk med — category: open source
  Why: wild. For a maintainer, every proven small finding (failing test attached, fix not yet applied) becomes a drafted issue ready for contributors, with the failing test, the file pointer and the expected fix size. Nothing is posted without a typed yes, since publishing is outward-facing.
  Done when: for 3 proven findings, 3 local issue drafts exist, each containing a failing test that fails on HEAD, and zero network calls were made.

- **Pre-write the postmortem for the likeliest incident (wild)** — FEATURE — value 3 — effort M — risk low — category: foresight
  Why: wild. For the top-ranked unfixed finding, write the incident report as if it had happened: timeline, impact, the one-line cause, and the guard that would have caught it. This turns a vague warning into something worth acting on, and the report is deleted automatically once the finding is fixed.
  Done when: the top finding has a postmortem draft naming the file and test, and the draft disappears when the finding's fix merges.

- **Let the user fire a "paste a stack trace, wake up to a repro" request (wild)** — FEATURE — value 4 — effort M — risk low — category: intake
  Why: wild-ish. The initiative loop has no entry for the user's own hunches. The user pastes a stack trace or log excerpt and scout works overnight: it finds the code path, writes a failing test, and bisects to the introducing commit. By morning there is a repro or a stated reason it could not make one.
  Done when: given a trace from a planted bug, the next morning card contains a failing test, the introducing commit, and a 3-line explanation; given an unreproducible trace, it says what it tried.

- **Flag dependency licence conflicts against the repo's own licence** — SECURITY — value 2 — effort S — risk low — category: compliance
  Why: assumption: "rotten deps" can mean legal rot. Read the licences in lockfiles and flag combinations the repo's declared licence forbids. Findings must cite the clause, with no legal verdict.
  Done when: a fixture with a GPL dependency in an MIT repo produces a finding citing both licence files, and a clean fixture produces none.

- **Chart a "green-means-what" score per repo** — FEATURE — value 4 — effort M — risk low — category: trust
  Why: proofs are only as good as the suite behind them. Combine skipped-test count, flake rate, mutation survivors in hot files and the share of tests that assert nothing, into one number with its reasons. Low scores soften how much weight a "proof" gets in ranking and in what scout is allowed to fix unattended.
  Done when: a fixture suite full of assert-free tests scores below one with real assertions, and a low score changes the autonomy tier shown in the run output.

Next question: What does the user actually do in the first 60 seconds after a night run (read, skim, ignore, undo), and has anyone measured that rather than assumed it?
Next question: When a proof is accepted and the fix merges, how does the user find out a month later that it held or regressed, and which verb carries that answer back into the ranking?
