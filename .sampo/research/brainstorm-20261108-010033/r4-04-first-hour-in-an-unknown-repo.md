# Brainstorm — lens: first-hour-in-an-unknown-repo

- **Audit the guards that don't guard** — FEATURE — value 5 — effort M — risk low — category: CI trust
  Why: assumption: in an unknown repo the first question is whether green means anything. The ideas so far run the repo's gates as the baseline but never check whether those gates can fail.
  Done when: on a fixture repo with 6 planted dead guards (a CI step with `continue-on-error`, a `|| true` after the test command, a disabled workflow, 3 `skip`/`xfail` tests, a lint rule set to off, a test glob that matches no files), the scout lists all 6, each with file:line and age from blame, and reports 0 on a clean fixture.

- **Distil a verified bootstrap script** — FEATURE — value 4 — effort M — risk low — category: onboarding
  Why: assumption: the first hour's real output is "how to get from clone to green". Existing ideas verify the onboarding map and rehearse a trivial change, but none emits a runnable artifact.
  Done when: the scout writes `bootstrap.sh` from the commands that actually succeeded, and running it in a fresh copy with no network beyond the declared registry reaches the same green baseline. Steps that failed or were skipped are listed with the cause.

- **Diff the env and config contract** — FEATURE — value 3 — effort S — risk low — category: docs drift
  Why: assumption: env vars, flags and config keys are the most common undocumented requirement, and a pattern scan finds them in any language. The mission asks for docs drift, but nothing so far checks this contract.
  Done when: on a fixture where 3 vars are read but undocumented and 2 documented ones are never read, the scout reports exactly those 5 and flags nothing else.

- **Map the executed surface by running the tests** — FEATURE — value 4 — effort L — risk med — category: repo map
  Why: assumption: a static map (layout, entry points) can't tell which code is live. The map in the pack is built from the file tree and cards. Coverage or trace output gives a "tests reach this, nothing reaches that" layer, which makes the dead-code and missing-test ranking evidence-based.
  Done when: on a fixture with one unreached module and one module reached by tests only, the map marks them differently, and ranking drops a finding in dead code below an equal one in live code.

- **Find bugs at the language seams** — FEATURE — value 4 — effort L — risk med — category: bug finding
  Why: assumption: in polyglot repos, bugs sit where contracts cross: API schema vs client types, SQL migrations vs ORM models, proto vs handlers. Per-language detectors never see these.
  Done when: on a fixture with one planted field-type mismatch between a schema and its consumer in each of 2 language pairs, both are found with a failing test or a proof snippet, and an aligned fixture gives no findings.

- **Audit repo mechanics and history weight** — FEATURE — value 3 — effort S — risk low — category: hygiene
  Why: assumption: first-contact pain is often mechanical: large blobs in history, committed build output, case-colliding filenames, broken submodules, mixed line endings, a slow clone. Nothing so far inspects this.
  Done when: on a fixture with a 20 MB committed binary, a case-collision pair and a dangling submodule, the scout reports all three with their cost (bytes, clone time), and a clean fixture gives zero.

- **Hash-prove the scan's footprint** — SECURITY — value 4 — effort S — risk low — category: trust
  Why: the standing intent is that unprompted actions stay local and reversible, and fencing initiative writes is already an idea. What's missing is a receipt the user can check at the end of the hour.
  Done when: before and after a first-hour run, a hash of the tracked tree plus the refs and remotes lists is identical, and the receipt prints "byte-identical" or lists each difference. A test that makes the scan touch a tracked file turns the receipt red.

- **Order intent questions by value of information** — FEATURE — value 3 — effort M — risk low — category: user interaction
  Why: a three-question budget exists, but nothing says which questions to spend it on. Assumption: a question is worth asking only if some answer would reorder the top five findings.
  Done when: on a fixture where only one of three candidate questions flips the ranking, the scout asks that one and records the other two as skipped with the default it assumed.

- **Audit licenses and notices** — FEATURE — value 3 — effort S — risk low — category: compliance
  Why: assumption: an unknown repo may have no LICENSE, a copyleft dependency inside a permissive project, or vendored code without its notice. A newcomer wants to know this early, and no idea so far covers it.
  Done when: a fixture with a GPL dependency in an MIT repo and a vendored file missing its header yields both findings; the clean fixture yields none.

- **Report intent drift since the first commits** (wild) — FEATURE — value 3 — effort M — risk low — category: archaeology
  Why: wild. Compare the README, directory names and exported API at the first 20 commits with HEAD, and say what the project set out to be and what it became. This catches the "why is there a second auth system" confusion that maps miss.
  Done when: on a fixture repo that pivoted at commit 30, the report names the pivot commit and two concepts that appeared and two that vanished, in under one screen.

- **Probe change cost with canonical micro-changes** (wild) — FEATURE — value 4 — effort L — risk med — category: repo map
  Why: wild. In a throwaway copy, an agent attempts three standard changes (add a config flag, rename a field, add an endpoint or CLI option) and records files touched, tests that had to change and wall time. Areas with a high change cost become a measured fear map rather than a guess.
  Done when: on a fixture with one clean area and one tangled area, the tangled one scores a measurably higher cost on all three, and the real checkout is untouched (the footprint receipt is green).

- **Bisect the date a project stops building** (wild) — FEATURE — value 3 — effort L — risk med — category: reproducibility
  Why: wild. Rebuild at release tags and pinned dependency dates in a cage to find the first date the documented install stops working. The answer is "rotten since 2025-03, because package X changed", which turns a vague rot warning into one cause.
  Done when: on a fixture with a lockfile-less dependency that broke at a known date, the bisect names that date within a month and names the dependency.

- **Seal a known-unknowns ledger the next session reads** (wild) — FEATURE — value 3 — effort S — risk low — category: continuity
  Why: wild. The hour ends with what could not be assessed (missing tool, needs network, too slow) and the price to close each gap. A later session resumes from it instead of re-scanning.
  Done when: killing the run at minute 40 and resuming runs only the ledger's open items, and the second run's output matches an uninterrupted run's.

Next question: Which of these first-hour checks give the user a reason to keep scout on after the hour is over?
Next question: If the repo's own tests are hostile, flaky or take 40 minutes, what does the first hour still prove, and can it say so plainly?
