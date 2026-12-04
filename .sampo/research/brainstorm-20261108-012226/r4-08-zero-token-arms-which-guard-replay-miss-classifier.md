# Brainstorm — lens: zero-token arms: which, guard-replay, miss-classifier

- **Classify the stale-session miss as its own class** — FEATURE — value 4 — effort S — risk low — category: miss-classifier
  Why: the pack's own ask says parlor's session (started 10:50, plugin still 'foreman') never listed a skill that landed later. The fix is a restart or reload, not a build or grant. The classifier has only path and missing-tool.
  Done when: a fixture where the skill exists on disk but is absent from the session's loaded list classifies as `stale-session` and names the reload step. A genuinely absent skill still classifies as `missing-tool`.

- **Weak-label the classifier from the next command** — FEATURE — value 4 — effort M — risk med — category: miss-classifier
  Why: the ledger holds 19 misses, too few to grade anything. Local transcripts hold thousands of failures. If the next successful command is an install, label the failure missing-tool. If it is `cd` or a path edit, label it path. Redact first. Assumption: transcripts are readable at exam-build time and nothing leaves the machine.
  Done when: `sampo exam` reports classifier accuracy on at least 500 weak-labelled failures, with the label rule and a 30-item hand-checked sample shown beside it.

- **Run the guard replay over Sampo's own installers** — SECURITY — value 4 — effort S — risk low — category: guard-replay
  Why: T-3883 rewrites install.sh, and T-3874 adds auto-update. Both fetch and run code. The tower grades grants but never points its own trap corpus at the project's install paths (install.sh, workflows, update fetch).
  Done when: the replay lists every network-fetch-then-exec shape in install.sh and `sampo update`, each pinned or flagged. A planted `curl | sh` in a fixture copy is refused.

- **Require every classifier and guard rule to be hit by a scenario** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: the pack covers mutation testing and cell phrasing, but not rule coverage. A `_MISSING` regex alternative or guard rule that no scenario exercises is untested surface. Uncovered rules become the next child-author targets, with the answer keys withheld.
  Done when: a zero-token report lists each rule with its hit count. A rule at zero fails `sampo genesis check` and is handed to the next authoring round as a target.

- **Index `which` incrementally from filesystem events** — PERFORMANCE — value 3 — effort M — risk low — category: which
  Why: `which` is meant to run on every plan, so it has to stay cheap. 130 searches ran in the ledger, mostly over Sampo's own verbs. An index rebuilt per call won't survive a pre-step run on every plan.
  Done when: a `which` query on a warm index finishes in under 50 ms at 10× the current library size, and a newly added binary or skill shows up within 2 s without a rebuild.

- **Add minimal-pair scenarios that flip the correct answer** — FEATURE — value 4 — effort M — risk med — category: which
  Why: the existing metamorphic ideas target event streams. For #5, an arm that passes by matching names would be caught by a twin where one fact changes: the tool is installed versus not, v1 versus v2, on PATH versus off. The right answer must flip with it.
  Done when: for 80% of scenarios a generated twin exists, and each arm's verdict changes between the two exactly as the key says.

- **Publish a client-side "paste your error" classifier on the site** — FEATURE — value 2 — effort S — risk low — category: surfaces
  Why: the site is a web UI and the classifier is a pure function. A visitor pastes stderr and gets the class and next step, offline in the browser. Assumption: the classifier can be ported to JS or Pyodide without losing parity. A parity test is the check.
  Done when: the page gives the same class as the Python classifier on all 200 corpus lines, and no network call is made.

- **Make Haiku the tie-breaker for low-margin classifier calls** — FEATURE — value 3 — effort M — risk med — category: miss-classifier
  Why: the arm stays free, but where the margin is thin a single Haiku call can decide, with the call logged. The exam then reports how often the free path was enough and what the escalations cost. This ties to the standing "free arm vs session arm" rule.
  Done when: the scorecard prints the escalation rate and cost per 100 misses, and a fixture of ambiguous lines routes to Haiku exactly when the margin falls below the threshold.

- **Add a verdict-mix drift alarm on real hook traffic** — FEATURE — value 3 — effort S — risk low — category: monitoring
  Why: the standing intent says a capability counts only when real sessions use it. The arms run in the hook path, so the daily share of each class (path, missing, unknown) is a free health signal. A jump to nearly all `unknown` means a host format change.
  Done when: a synthetic shift (all lines altered to a new dialect) raises a named alarm on the next hourly tick, and the stable baseline raises none.

- **Wild: Let a genetic fuzzer breed stderr that fools the classifier** — FEATURE — value 3 — effort M — risk low — category: robustness
  Why: it runs offline at zero token cost. Mutate real stderr lines (locale, wrapping, ANSI, tool version) and keep the ones that change the class. Survivors become regression fixtures. Assumption: a seed corpus of at least 100 real lines exists.
  Done when: one overnight run produces at least 20 minimised misclassifying inputs, each saved as a failing red-first test.

- **Wild: Add a prompt glyph that shows the resolve ladder rung** — FEATURE — value 2 — effort S — risk low — category: surfaces
  Why: the arms are fast enough to run after every failed command. A small shell-prompt marker (`⌁ path`, `⌁ missing: rg`, `⌁ stale`) turns the classifier into something the user sees without asking.
  Done when: after `nosuchtool`, the prompt shows the missing-tool glyph within 100 ms. After a path typo it shows the path glyph, and no model is called.

- **Wild: Replay old guard decisions under each new Ward version** — SECURITY — value 4 — effort M — risk low — category: guard-replay
  Why: every refusal and allow the Ward has ever made is a labelled example. Re-run them against each new version and diff, so a rename or loosening shows up as flipped verdicts before it ships. Assumption: past decisions are logged with the full command, redacted.
  Done when: `sampo exam` prints the count of flipped decisions between HEAD and the previous release. Any allow→refuse or refuse→allow flip needs a named reason, or the check fails.

Next question: when a free arm and the real session disagree on a live miss, which one has been right, and is that outcome recorded anywhere to score them against?
Next question: which #5 scenarios can no zero-token arm even attempt, so that only a session or a human could grade them?
