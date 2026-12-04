# Brainstorm — lens: corrections

- **Fan out every fact change across its citations** — FEATURE — value 5 — effort M — risk low — category: premise
  Why: the 5-hour window steer changed SESSION_K from 2 to 4, and the pack shows no sweep for other places that assumed the old window (the `--pace` code, the docs and site, usage-limit waits, test fixtures). Assumption: such places exist.
  Done when: storing a steer that contradicts an old fact lists each file, constant or doc line citing it, and a planted stale citation is listed in a test.

- **Date each correction to its earliest predictable commit** — FEATURE — 4 — M — low — exam
  Why: the user's recent asks (the stale live server, the lane cap miscount, the missing ship after trains) each have a first commit from which the failure was derivable. Their lead-time target is currently unknown.
  Done when: for 5 past corrections, `sampo scorecard` prints the earliest predictable commit and the days until the user asked, from git alone.

- **Split every correction into a premise class and a mechanism class** — FEATURE — 4 — S — low — exam
  Why: the corrections divide into stale facts ("no 5-hour window"), never-true facts (the dropped "premise refuted" tasks), and missing mechanisms (the hand closes behind T-3857 and T-3867). The pack suggests each needs a different detector.
  Done when: the exam reports recall per class over 20 labelled corrections and the weakest class opens a task.

- **Gate PERFORMANCE filings on a measured share** — FIX — 4 — S — low — filing
  Why: the dropped zygote task was refuted because interpreter start-up was only 4.5% of test CPU, and "lane land close reruns tests" was refuted as outdated. Both were filed without a profile.
  Done when: a PERFORMANCE capture without a measured share of the target path above a set floor is refused with one line, and a test files one with a profile and one without.

- **Scrub the exam before the site sees it** — SECURITY — 5 — S — low — privacy
  Why: the standing rule publishes site/genesis data on every tower change, and anticipation scenarios are built from the user's own words and paths. Assumption: nothing scrubs them today.
  Done when: `sampo genesis live` aborts if its output contains the user's email, home path or a verbatim steer, shown by a planted canary.

- **Keep correction text local and send children only class labels** — SECURITY — 4 — M — low — privacy
  Why: brainstorm packs and tool-less children already receive the user's verbatim asks, and a corrections corpus would add more. Assumption: remote children are the default.
  Done when: with local-only set, a children dry run prints a payload containing class labels and paraphrases, with zero verbatim user sentences.

- **Rehearse each auto-update on a copy of real state with lanes in flight** — SECURITY — 5 — M — med — update
  Why: T-3874 makes updates automatic and on by default, and the pack already shows the live server and running sessions holding stale code. An update mid-train or mid-lane is the obvious next failure.
  Done when: `sampo update --auto` refuses while a train or land is running, and a throwaway-clone dry run reports migrations, doctor and the Ward canary result before anything is applied.

- **Draw a reliability diagram with a table twin** — FEATURE — 3 — M — low — ui
  Why: the exam scores forecasts but the user only sees a scorecard line. Forecasts need to show whether "70% likely" comes true 70% of the time, with severity shown by shape as well as colour.
  Done when: the Board shows a calibration chart with an empty state under 10 resolved forecasts, a text table with the same numbers, and a reduced-motion variant.

- **Cap the anticipation sweep in CPU-seconds and cache probes by input hash** — PERFORMANCE — 3 — S — low — cost
  Why: the hourly tick already exists, and the pack shows cache reads dominating cost. A sweep that re-runs unchanged probes spends that budget for nothing. Assumption: sweeps are not yet incremental.
  Done when: a second sweep over an unchanged tree runs zero probes, and the scorecard prints CPU-seconds per confirmed forecast.

- **Run the suite against a host stub from the past** *(wild)* — FEATURE — 4 — M — med — exam
  Why: a stub of an older Claude Code (5-hour window present, old plugin name, old hook payloads) finds the places that still depend on, or no longer cover, an older host. Users on older versions will hit these, and the new-host stub can't show them.
  Done when: a stubbed old host runs `sampo doctor` and the hook bench, and every difference from the current host is listed.

- **Draw the corrections as a constellation with empty regions** *(wild)* — FEATURE — 3 — M — low — ui
  Why: placing each correction by area and premise class makes the empty regions visible, which is where untested siblings of known misses sit. Selecting a region spawns a sibling-probe task.
  Done when: the Board renders at least 20 points from the ask log, and selecting an empty region files one probe task with its area and class.

- **Write the apology and the undo before each update** *(wild)* — FEATURE — 3 — S — low — update
  Why: before an update lands, Sampo drafts the note it would send if the update broke things (what changed, the one-line undo, which lanes are affected). Assumption: the user would read it in the update's yes card.
  Done when: every `sampo update` prints that note first, and the undo line restores the prior version in a test.

Next question: Which of the user's 2026-11-07/08 corrections would a model-free grep of the repo have predicted, and which needed judgment?
Next question: When the user's correction only reverses a steer, does the fix list include everything the old steer touched?
